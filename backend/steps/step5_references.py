"""
Step 5 — Reference List Extraction
Locates the reference section in the document and splits it into individual entries.
"""
import re
from models import RefEntry

# Heuristic markers for where the reference section begins
REFERENCE_HEADERS = {"references", "bibliography", "works cited", "literature cited"}


def extract_references(blocks: list[dict]) -> list[RefEntry]:
    """
    Find the reference section and split into individual reference entries.
    Returns an ordered list of RefEntry objects.
    """
    ref_start = _find_ref_section(blocks)
    if ref_start is None:
        return []

    # Collect all text from the reference section onward
    raw_ref_text = "\n".join(
        b["text"] for b in blocks[ref_start:]
        if b["text"].strip() and b["text"].lower().strip() not in REFERENCE_HEADERS
    )

    return _split_entries(raw_ref_text)


def _find_ref_section(blocks: list[dict]) -> int | None:
    """Return the index of the first block in the references section."""
    for i, block in enumerate(blocks):
        text_lower = block["text"].lower().strip()
        btype = block.get("block_type", "")
        if btype == "reference_list" or text_lower in REFERENCE_HEADERS:
            return i + 1  # start after the header
    return None


def _split_entries(text: str) -> list[RefEntry]:
    """
    Split a blob of reference text into individual entries.
    Handles: numbered (1. / [1]), lettered, and unmarked references.
    """
    entries = []

    # Strategy 1: Numbered references like "1." or "[1]"
    numbered = re.split(r'\n(?=\[\d+\]|\d+\.)', text)
    if len(numbered) > 1:
        for i, entry in enumerate(numbered):
            entry = entry.strip()
            # Strip the number prefix
            entry = re.sub(r'^(\[\d+\]|\d+\.)\s*', '', entry)
            if entry:
                entries.append(RefEntry(index=i + 1, raw_text=entry))
        return entries

    # Strategy 2: Blank line separation
    # If the text has clear paragraph breaks, treat each as a distinct reference.
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
    if len(paragraphs) > 1 and len(paragraphs) < 100:
        for i, p in enumerate(paragraphs):
            # Strip leading numbers just in case
            p = re.sub(r'^(\[\d+\]|\d+\.)\s*', '', p)
            entries.append(RefEntry(index=i + 1, raw_text=p))
        return entries

    # Strategy 3: Author-Year entries — split by lines where a new reference starts
    # (Capital letter after newline followed by author-like text)
    lines = text.split("\n")
    current = []
    idx = 1
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # New reference: starts with a capital letter and author-like pattern
        # e.g. "Smith, J." or "Doe A." or "Smith J 2020"
        if current and re.match(r'^[A-Z][a-zÀ-ÿ]+,?\s*([A-Z]\.?|\d{4})', line) and len(current) > 0:
            combined = " ".join(current).strip()
            if combined:
                entries.append(RefEntry(index=idx, raw_text=combined))
                idx += 1
                current = []
        current.append(line)

    # Don't forget the last one
    if current:
        combined = " ".join(current).strip()
        if combined:
            entries.append(RefEntry(index=idx, raw_text=combined))

    return entries
