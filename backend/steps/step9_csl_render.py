"""
Step 9 — Citation Rendering (CSL Engine)
Uses citeproc-py with bundled CSL style files to deterministically render
citations and bibliography entries. No LLM involved.
"""
import os
import json
from models import RefMetadata

# Map our style names to citeproc-py style identifiers
STYLE_MAP = {
    "apa": "apa",
    "ieee": "ieee",
    "vancouver": "vancouver",
    "chicago": "chicago-author-date",
    "mla": "modern-language-association",
}


def render_citations(
    metadata_list: list[RefMetadata],
    citation_style: str = "apa",
) -> dict:
    """
    Render all references using the CSL engine.
    Returns {
        "in_text":  { ref_index: "formatted inline citation string" },
        "bibliography": [ "formatted full reference string", ... ]
    }
    """
    if not metadata_list:
        return {"in_text": {}, "bibliography": []}

    style_key = STYLE_MAP.get(citation_style.lower(), "apa")

    try:
        return _render_with_citeproc(metadata_list, style_key)
    except Exception as e:
        print(f"[Step 9] citeproc rendering failed: {e}. Using fallback renderer.")
        return _fallback_render(metadata_list, citation_style.lower())


def _render_with_citeproc(metadata_list: list[RefMetadata], style_key: str) -> dict:
    """Use citeproc-py to render citations."""
    from citeproc import CitationStylesStyle, CitationStylesBibliography
    from citeproc import Citation, CitationItem
    from citeproc.source.json import CiteProcJSON

    # Build citeproc-compatible source data
    csl_data = []
    for meta in metadata_list:
        item = {
            "id": str(meta.ref_index),
            "type": "article-journal",
            "title": meta.title or meta.raw_text[:80],
            "author": [
                _split_name(a) for a in meta.authors
            ],
            "issued": {"date-parts": [[meta.year or 2000]]},
            "DOI": meta.doi or "",
        }
        if meta.journal:
            item["container-title"] = meta.journal
        if meta.volume:
            item["volume"] = meta.volume
        if meta.issue:
            item["issue"] = meta.issue
        if meta.pages:
            item["page"] = meta.pages
        csl_data.append(item)

    # Load CSL style
    csl_dir = os.path.join(os.path.dirname(__file__), "..", "csl")
    style_path = os.path.join(csl_dir, f"{style_key}.csl")
    
    # If CSL files are missing, don't even try - just use fallback
    if not os.path.exists(style_path):
        return _fallback_render(metadata_list, style_key)

    bib_source = CiteProcJSON(csl_data)
    style = CitationStylesStyle(style_path, validate=False)
    bibliography = CitationStylesBibliography(style, bib_source)

    # Render citations for each item
    in_text = {}
    citations_to_render = []
    for meta in metadata_list:
        cit_item = CitationItem(str(meta.ref_index))
        cit = Citation([cit_item])
        bibliography.register(cit)
        citations_to_render.append((meta.ref_index, cit))

    for ref_index, cit in citations_to_render:
        try:
            item = bib_source[str(ref_index)]
            if style_key in ("ieee", "vancouver"):
                in_text[str(ref_index)] = f"[{ref_index}]"
            else:
                authors = item.get("author", [])
                lastname = authors[0].get("family", "Unknown") if authors else "Unknown"
                year = item.get("issued", {}).get("date-parts", [[2000]])[0][0]
                in_text[str(ref_index)] = f"({lastname}, {year})"
        except Exception:
            in_text[str(ref_index)] = f"[{ref_index}]"

    # Render bibliography
    bibliography.sort()
    bib_strings = [str(entry) for entry in bibliography.bibliography()]

    return {
        "in_text": in_text,
        "bibliography": bib_strings,
    }


def _fallback_render(metadata_list: list[RefMetadata], style: str) -> dict:
    """
    Simple deterministic fallback renderer (no CSL files needed).
    Handles APA, IEEE, and Vancouver basics.
    """
    bibliography = []
    in_text = {}

    for i, meta in enumerate(metadata_list):
        authors = meta.authors or ["Unknown Author"]
        year = meta.year or "n.d."
        title = meta.title or meta.raw_text[:80]
        journal = meta.journal or ""
        doi_str = f" https://doi.org/{meta.doi}" if meta.doi else ""
        volume = meta.volume or ""
        issue = meta.issue or ""
        pages = meta.pages or ""

        if style == "apa":
            # APA 7: Author, A. A., & Author, B. B. (Year). Title. Journal, Volume(Issue), pages. DOI
            author_str = _apa_authors(authors)
            vol_issue = f"{volume}({issue})" if volume and issue else volume or ""
            page_str = f", {pages}" if pages else ""
            entry = f"{author_str} ({year}). {title}. *{journal}*, {vol_issue}{page_str}.{doi_str}"
            in_text[meta.ref_index] = f"({_last_name(authors[0])}, {year})"

        elif style == "ieee":
            # IEEE: [N] A. Author, "Title," Journal, vol. X, no. Y, pp. Z, Year.
            author_str = ", ".join(_ieee_author(a) for a in authors[:3])
            if len(authors) > 3:
                author_str += " et al."
            vol_str = f"vol. {volume}, " if volume else ""
            no_str = f"no. {issue}, " if issue else ""
            pp_str = f"pp. {pages}, " if pages else ""
            entry = f'[{meta.ref_index}] {author_str}, "{title}," {journal}, {vol_str}{no_str}{pp_str}{year}.{doi_str}'
            in_text[meta.ref_index] = f"[{meta.ref_index}]"

        elif style == "vancouver":
            # Vancouver: N. Author AB, Author CD. Title. Journal. Year;Vol(Issue):pages.
            author_str = ", ".join(_van_author(a) for a in authors[:6])
            if len(authors) > 6:
                author_str += ", et al."
            vol_issue = f"{volume}({issue})" if volume and issue else volume or ""
            entry = f"{meta.ref_index}. {author_str}. {title}. {journal}. {year};{vol_issue}:{pages}.{doi_str}"
            in_text[meta.ref_index] = f"[{meta.ref_index}]"

        else:
            entry = f"{', '.join(authors)} ({year}). {title}. {journal}.{doi_str}"
            in_text[meta.ref_index] = f"({_last_name(authors[0])}, {year})"

        bibliography.append(entry)

    return {"in_text": in_text, "bibliography": bibliography}


# ── Author formatting helpers ──────────────────────────────────────────────────

def _split_name(full: str) -> dict:
    parts = full.strip().split()
    if len(parts) >= 2:
        return {"family": parts[0], "given": " ".join(parts[1:])}
    return {"family": full, "given": ""}

def _last_name(full: str) -> str:
    return full.strip().split()[0] if full.strip() else "Unknown"

def _apa_authors(authors: list[str]) -> str:
    if not authors:
        return "Unknown Author"
    if len(authors) == 1:
        return _last_name(authors[0])
    if len(authors) <= 2:
        return " & ".join(_last_name(a) for a in authors)
    return ", ".join(_last_name(a) for a in authors[:6]) + (", et al." if len(authors) > 6 else "")

def _ieee_author(full: str) -> str:
    parts = full.strip().split()
    if len(parts) >= 2:
        initials = ". ".join(p[0] for p in parts[1:]) + "."
        return f"{initials} {parts[0]}"
    return full

def _van_author(full: str) -> str:
    parts = full.strip().split()
    if len(parts) >= 2:
        initials = "".join(p[0] for p in parts[1:])
        return f"{parts[0]} {initials}"
    return full
