"""
Step 2 — Markdown Intermediate Representation
Converts parsed blocks into clean Markdown (no Pandoc required).
This is our internal IR — all subsequent steps work on this Markdown.
"""


def to_markdown(blocks: list[dict]) -> str:
    """
    Convert a list of labeled block dicts into a well-formed Markdown string.
    DOCX → blocks → Markdown is the Pandoc-free conversion path.
    """
    lines = []
    in_abstract = False
    in_refs = False

    for block in blocks:
        btype = block.get("block_type", "paragraph")
        text = block.get("text", "").strip()
        level = block.get("level")

        if not text:
            continue

        if btype == "title":
            lines.append(f"# {text}")
        elif btype == "authors":
            lines.append(f"**{text}**")
        elif btype == "abstract":
            if not in_abstract:
                lines.append("## Abstract")
                in_abstract = True
            
            clean_text = text
            if clean_text.lower().startswith("abstract\n") or clean_text.lower().startswith("summary\n"):
                clean_text = clean_text.split("\n", 1)[1].strip()
            elif clean_text.lower().strip() in ("abstract", "summary"):
                clean_text = ""
                
            if clean_text:
                lines.append(clean_text)
        elif btype == "heading":
            depth = level if level and 1 <= level <= 6 else 2
            lines.append(f"{'#' * depth} {text}")
            if text.lower().strip() in ("abstract", "summary"):
                in_abstract = True
            if text.lower().strip() in ("references", "bibliography", "works cited", "literature cited"):
                in_refs = True

        elif btype == "figure_caption":
            lines.append(f"*{text}*")
        elif btype == "table_caption":
            lines.append(f"**{text}**")
        elif btype == "reference_list":
            if not in_refs:
                lines.append("## References")
                in_refs = True
            if text.lower().strip() not in ("references", "bibliography", "works cited", "literature cited"):
                lines.append(text)
        else:
            lines.append(text)

        lines.append("")  # blank line between blocks

    return "\n".join(lines)


def markdown_to_plain(markdown_text: str) -> str:
    """
    Strip Markdown syntax to get clean plain text.
    Used for before/after comparison in the frontend.
    """
    import re
    text = re.sub(r"#{1,6}\s+", "", markdown_text)   # headings
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)      # bold
    text = re.sub(r"\*(.*?)\*", r"\1", text)           # italic
    text = re.sub(r"`(.*?)`", r"\1", text)             # inline code
    return text.strip()
