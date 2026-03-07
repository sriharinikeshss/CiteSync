"""
Step 6 — Reference Metadata Resolution
Queries CrossRef and OpenAlex APIs to resolve raw reference strings
into authoritative structured metadata. Results are cached to SQLite.
"""
import re
import json
import os
import sqlite3
import hashlib
import requests
from models import RefEntry, RefMetadata

CACHE_PATH = os.path.join(os.path.dirname(__file__), "..", "cache", "metadata_cache.db")
CROSSREF_URL = "https://api.crossref.org/works"
OPENALEX_URL = "https://api.openalex.org/works"
EMAIL = "citesync@demo.com"  # polite pool for CrossRef


from concurrent.futures import ThreadPoolExecutor
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def _get_retry_session() -> requests.Session:
    """Create a requests session with exponential backoff for resilience."""
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504]
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.mount("http://", HTTPAdapter(max_retries=retry))
    return session

def resolve_metadata(references: list[RefEntry]) -> list[RefMetadata]:
    """Resolve each reference entry to structured metadata in parallel."""
    _init_db()
    
    # 1. Check cache first for all entries (sequentially, fast)

    results_map = {}
    to_resolve = []
    
    for ref in references:
        meta = _lookup_cache(ref.raw_text)
        if meta:
            results_map[ref.index] = meta
        else:
            to_resolve.append(ref)
            
    if not to_resolve:
        return [results_map[r.index] for r in references]

    # 2. Resolve missing entries in parallel
    print(f"[Step 6] Resolving {len(to_resolve)} new references in parallel...")
    
    def _resolve_single(ref: RefEntry) -> RefMetadata:
        meta = _query_crossref(ref) or _query_openalex(ref)
        if meta:
            _save_cache(ref.raw_text, meta)
            return meta
        return RefMetadata(ref_index=ref.index, raw_text=ref.raw_text, resolved=False)

    with ThreadPoolExecutor(max_workers=10) as executor:
        resolved_list = list(executor.map(_resolve_single, to_resolve))
        
    for meta in resolved_list:
        results_map[meta.ref_index] = meta
        
    return [results_map[r.index] for r in references]


# ── Cache ──────────────────────────────────────────────────────────────────────

def _init_db():
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    conn = sqlite3.connect(CACHE_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS metadata_cache (
            hash TEXT PRIMARY KEY,
            raw_text TEXT,
            metadata_json TEXT
        )
    """)
    conn.commit()
    conn.close()


def _lookup_cache(raw_text: str) -> RefMetadata | None:
    h = hashlib.md5(raw_text.encode()).hexdigest()
    conn = sqlite3.connect(CACHE_PATH)
    row = conn.execute("SELECT metadata_json FROM metadata_cache WHERE hash=?", (h,)).fetchone()
    conn.close()
    if row:
        try:
            return RefMetadata(**json.loads(row[0]))
        except Exception:
            return None
    return None


def _save_cache(raw_text: str, meta: RefMetadata):
    h = hashlib.md5(raw_text.encode()).hexdigest()
    conn = sqlite3.connect(CACHE_PATH)
    conn.execute(
        "INSERT OR REPLACE INTO metadata_cache (hash, raw_text, metadata_json) VALUES (?,?,?)",
        (h, raw_text, meta.model_dump_json()),
    )
    conn.commit()
    conn.close()


# ── CrossRef ──────────────────────────────────────────────────────────────────

def _query_crossref(ref: RefEntry) -> RefMetadata | None:
    try:
        session = _get_retry_session()
        resp = session.get(
            CROSSREF_URL,
            params={"query.bibliographic": ref.raw_text[:200], "rows": 1},
            headers={"User-Agent": f"CiteSync/1.0 (mailto:{EMAIL})"},
            timeout=5,
        )
        data = resp.json()
        items = data.get("message", {}).get("items", [])
        if not items:
            return None
        item = items[0]
        meta = _crossref_to_meta(ref, item)
        if _is_confident_match(ref, meta):
            return meta
        return None
    except Exception as e:
        print(f"[Step 6] CrossRef error: {e}")
        return None

def _is_confident_match(ref: RefEntry, meta: RefMetadata) -> bool:
    """Ensure the API result actually matches the original raw string."""
    import re
    if not meta.title:
        return False
        
    raw = ref.raw_text.lower()
    
    # 1. Author match check
    author_match = False
    if meta.authors:
        for author in meta.authors:
            # Check the last name of each author
            last_name = author.split()[-1].lower()
            last_name_clean = re.sub(r'[^a-z]', '', last_name)
            if len(last_name_clean) > 2 and last_name_clean in raw:
                author_match = True
                break
                
    # 2. Title token match check
    title_tokens = [w.lower() for w in meta.title.split() if len(w) > 3]
    token_matches = sum(1 for t in title_tokens if t in raw)
    
    # If the author matches, we accept a partial title match (at least 1 significant word)
    if author_match and token_matches >= 1:
        return True
        
    # If the author does NOT match (or API returned no authors), 
    # we demand a 100% perfect match of all significant title tokens.
    if title_tokens and token_matches == len(title_tokens):
        return True
            
    return False


def _crossref_to_meta(ref: RefEntry, item: dict) -> RefMetadata:
    authors = [
        f"{a.get('family', '')} {a.get('given', '')}".strip()
        for a in item.get("author", [])
    ]
    year = None
    date_parts = item.get("published", {}).get("date-parts", [[]])
    if date_parts and date_parts[0]:
        year = date_parts[0][0]

    titles = item.get("title", [])
    journal_list = item.get("container-title", [])

    return RefMetadata(
        ref_index=ref.index,
        raw_text=ref.raw_text,
        authors=authors,
        title=titles[0] if titles else None,
        journal=journal_list[0] if journal_list else None,
        year=year,
        doi=item.get("DOI"),
        volume=str(item.get("volume", "")) or None,
        issue=str(item.get("issue", "")) or None,
        pages=item.get("page"),
        resolved=True,
    )


# ── OpenAlex ─────────────────────────────────────────────────────────────────

def _query_openalex(ref: RefEntry) -> RefMetadata | None:
    try:
        session = _get_retry_session()
        resp = session.get(
            OPENALEX_URL,
            params={"search": ref.raw_text[:200], "per-page": 1},
            timeout=5,
        )
        data = resp.json()
        results = data.get("results", [])
        if not results:
            return None
        item = results[0]
        meta = _openalex_to_meta(ref, item)
        if _is_confident_match(ref, meta):
            return meta
        return None
    except Exception as e:
        print(f"[Step 6] OpenAlex error: {e}")
        return None


def _openalex_to_meta(ref: RefEntry, item: dict) -> RefMetadata:
    authors = [
        a.get("author", {}).get("display_name", "")
        for a in item.get("authorships", [])
    ]
    pub_year = item.get("publication_year")
    journal_name = None
    if item.get("primary_location"):
        src = item["primary_location"].get("source") or {}
        journal_name = src.get("display_name")

    return RefMetadata(
        ref_index=ref.index,
        raw_text=ref.raw_text,
        authors=[a for a in authors if a],
        title=item.get("display_name"),
        journal=journal_name,
        year=pub_year,
        doi=item.get("doi", "").replace("https://doi.org/", "") if item.get("doi") else None,
        resolved=True,
    )
