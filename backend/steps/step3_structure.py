"""
Step 3 — Document Structure Detection
Uses heuristic rules first; falls back to Gemini AI for ambiguous blocks.
"""
import re
from ai_client import classify_structure

# Known section header keywords
SECTION_KEYWORDS = {
    "abstract": "abstract",
    "introduction": "heading",
    "background": "heading",
    "literature review": "heading",
    "related work": "heading",
    "methodology": "heading",
    "methods": "heading",
    "materials and methods": "heading",
    "results": "heading",
    "discussion": "heading",
    "conclusion": "heading",
    "conclusions": "heading",
    "acknowledgements": "heading",
    "acknowledgments": "heading",
    "references": "reference_list",
    "bibliography": "reference_list",
    "works cited": "reference_list",
    "appendix": "heading",
    "figures": "heading",
    "tables": "heading",
}


def detect_structure(blocks: list[dict]) -> list[dict]:
    """
    Apply heuristic labeling to blocks. Ambiguous blocks are sent to AI.
    Modifies and returns the blocks list.
    """
    blocks = _heuristic_pass(blocks)
    blocks = _title_author_pass(blocks)
    blocks = classify_structure(blocks)  # AI handles remaining "other" blocks
    return blocks


def _heuristic_pass(blocks: list[dict]) -> list[dict]:
    for block in blocks:
        text_lower = block["text"].lower().strip()

        # Skip already-classified blocks
        if block["block_type"] not in ("other", None):
            continue

        # Keyword match
        if text_lower in SECTION_KEYWORDS:
            block["block_type"] = SECTION_KEYWORDS[text_lower]
            block["level"] = 1 if block["block_type"] == "heading" else None
            continue

        # Figure / table captions
        if re.match(r"^(figure|fig\.)\s*\d+", text_lower):
            block["block_type"] = "figure_caption"
            continue
        if re.match(r"^table\s*\d+", text_lower):
            block["block_type"] = "table_caption"
            continue

        # Numbered references (e.g., "1. Smith J, ...")
        if re.match(r"^\d+\.\s+\w", block["text"]):
            block["block_type"] = "reference_list"
            continue

    return blocks


def _title_author_pass(blocks: list[dict]) -> list[dict]:
    """
    The first 1-5 non-empty blocks at the top of the document are likely
    title, authors, and affiliations if they're short and unformatted.
    """
    top_blocks = [b for b in blocks if b["block_type"] in ("other", None)][:5]

    if top_blocks:
        # First block is title
        top_blocks[0]["block_type"] = "title"

        # Second block: if it looks like a name list → authors
        if len(top_blocks) > 1:
            second = top_blocks[1]
            text = second["text"]
            # Author heuristic: commas + short words (names) + no sentence structure
            if len(text) < 150 and not text.endswith("."):
                second["block_type"] = "authors"
                
        # Protect blocks 3-5 (affiliations, emails) from being caught as abstract
        # We explicitly label them "other" so the heuristic/AI pass handles them safely,
        # but the abstract labeling often happens via LLM anyway.
        for i in range(2, len(top_blocks)):
            if len(top_blocks[i]["text"]) < 100:
                top_blocks[i]["block_type"] = "author_info"

    return blocks
