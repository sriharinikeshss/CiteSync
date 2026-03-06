"""
Step 4 — In-Text Citation Detection
Uses regex to detect all standard academic citation formats.
"""
import re
from models import CitationMatch


# ── Regex patterns ─────────────────────────────────────────────────────────────

# APA / MLA author-year:  (Smith, 2020) | (Smith & Jones, 2020) | (Smith et al., 2020)
AUTHOR_YEAR_RE = re.compile(
    r'\(([A-Z][a-zÀ-ÿ]+(?:\s+(?:et al\.|&|and)\s+[A-Z][a-zÀ-ÿ]+)?),\s*(\d{4}[a-z]?)\)'
)

# IEEE / Vancouver numeric:  [1] | [1,2] | [1-3]
NUMERIC_RE = re.compile(r'\[(\d+(?:[,\-]\s*\d+)*)\]')

# Narrative:  Smith et al. (2021) | Smith (2020)
NARRATIVE_RE = re.compile(
    r'([A-Z][a-zÀ-ÿ]+(?:\s+et al\.)?)\s+\((\d{4}[a-z]?)\)'
)


def detect_citations(blocks: list[dict]) -> list[CitationMatch]:
    """
    Scan all text blocks for in-text citations.
    Returns a flat list of CitationMatch objects.
    """
    matches = []
    seen_keys = set()

    for block in blocks:
        text = block["text"]
        idx = block["index"]

        # Author-year
        for m in AUTHOR_YEAR_RE.finditer(text):
            key = _normalize_key(m.group(1), m.group(2))
            if key not in seen_keys:
                matches.append(CitationMatch(
                    raw=m.group(0),
                    format="author_year",
                    key=key,
                    block_index=idx,
                ))
                seen_keys.add(key)

        # Numeric (e.g., [1], [1, 2], [1-3])
        for m in NUMERIC_RE.finditer(text):
            # Split by comma or semicolon
            parts = re.split(r"[,;]", m.group(1))
            for part in parts:
                part = part.strip()
                if not part:
                    continue
                
                # Check for range: [1-3]
                if "-" in part:
                    try:
                        start_str, end_str = part.split("-", 1)
                        start, end = int(start_str.strip()), int(end_str.strip())
                        # Standard safety: only expand if range is reasonable
                        if 0 < start < end < start + 100:
                            for num in range(start, end + 1):
                                key = str(num)
                                if key not in seen_keys:
                                    matches.append(CitationMatch(
                                        raw=f"[{key}]",
                                        format="numeric",
                                        key=key,
                                        block_index=idx,
                                    ))
                                    seen_keys.add(key)
                        continue
                    except ValueError:
                        pass # Fall back to treating as a string key
                
                if part not in seen_keys:
                    matches.append(CitationMatch(
                        raw=f"[{part}]",
                        format="numeric",
                        key=part,
                        block_index=idx,
                    ))
                    seen_keys.add(part)

        # Narrative (only if no author-year found in same span to avoid double-counting)
        for m in NARRATIVE_RE.finditer(text):
            key = _normalize_key(m.group(1), m.group(2))
            if key not in seen_keys:
                matches.append(CitationMatch(
                    raw=m.group(0),
                    format="narrative",
                    key=key,
                    block_index=idx,
                ))
                seen_keys.add(key)

    return matches


def _normalize_key(author: str, year: str) -> str:
    """Create a consistent citation key: smithjones2020"""
    author_clean = author.lower()
    author_clean = re.sub(r'\s+(et al\.|&|and)\s+.*', '', author_clean)
    author_clean = re.sub(r'\s+', '', author_clean)
    return f"{author_clean}{year}"
