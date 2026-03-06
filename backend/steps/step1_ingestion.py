"""
Step 1 — File Ingestion
Converts uploaded DOCX, PDF, or TXT files into a list of raw text blocks.
"""
import io
from typing import Optional


def ingest(file_bytes: bytes, filename: str) -> dict:
    """
    Entry point for ingestion. Routes to correct parser by file extension.
    Returns: { "blocks": [...], "raw_text": str, "file_type": str }
    """
    name = filename.lower()
    if name.endswith(".docx"):
        return _parse_docx(file_bytes)
    elif name.endswith(".pdf"):
        return _parse_pdf(file_bytes)
    elif name.endswith(".txt") or name.endswith(".md"):
        return _parse_txt(file_bytes)
    else:
        # Best-effort: try as text
        return _parse_txt(file_bytes)


def _parse_docx(file_bytes: bytes) -> dict:
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    blocks = []
    raw_lines = []

    for i, para in enumerate(doc.paragraphs):
        para_text = para.text.strip()
        if not para_text:
            continue

        # Split by manual line breaks to treat each physical line as a semantic unit
        # This matches the behavior of _parse_txt and _parse_pdf
        lines = [line.strip() for line in para_text.split("\n") if line.strip()]

        for text in lines:
            # Detect style hints from Word styles
            style_name = para.style.name.lower() if para.style else ""
            type_hint = _docx_style_to_hint(style_name, text)

            # Detect heading level
            level = None
            if "heading" in style_name:
                try:
                    level = int(style_name.split()[-1])
                except (ValueError, IndexError):
                    level = 1

            blocks.append({
                "index": len(blocks),
                "text": text,
                "block_type": type_hint,
                "level": level,
                "raw_style": para.style.name if para.style else None,
            })
            raw_lines.append(text)

    return {
        "blocks": blocks,
        "raw_text": "\n\n".join(raw_lines),
        "file_type": "docx",
    }


def _parse_pdf(file_bytes: bytes) -> dict:
    import pdfplumber
    blocks = []
    raw_lines = []

    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
            for line in text.split("\n"):
                line = line.strip()
                if not line:
                    continue
                type_hint = _text_to_hint(line)
                blocks.append({
                    "index": len(blocks),
                    "text": line,
                    "block_type": type_hint,
                    "level": None,
                    "raw_style": None,
                })
                raw_lines.append(line)

    return {
        "blocks": blocks,
        "raw_text": "\n\n".join(raw_lines),
        "file_type": "pdf",
    }


def _parse_txt(file_bytes: bytes) -> dict:
    text = file_bytes.decode("utf-8", errors="replace")
    blocks = []
    raw_lines = []

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        type_hint = _text_to_hint(line)
        blocks.append({
            "index": len(blocks),
            "text": line,
            "block_type": type_hint,
            "level": None,
            "raw_style": None,
        })
        raw_lines.append(line)

    return {
        "blocks": blocks,
        "raw_text": "\n\n".join(raw_lines),
        "file_type": "txt",
    }


def _docx_style_to_hint(style_name: str, text: str) -> str:
    """Map a Word style name to a semantic block type."""
    if "heading 1" in style_name:
        return "heading"
    elif "heading" in style_name:
        return "heading"
    elif "title" in style_name:
        return "title"
    elif "abstract" in style_name:
        return "abstract"
    else:
        return _text_to_hint(text)


def _text_to_hint(text: str) -> str:
    """Heuristic type hint from raw text content."""
    lower = text.lower().strip()
    if lower in ("abstract", "summary"):
        return "abstract"
    if lower in ("references", "bibliography", "works cited", "literature cited"):
        return "reference_list"
    # Added space to prevent matching the heading "Figures"
    if lower.startswith("figure ") or lower.startswith("fig.") or lower.startswith("fig "):
        return "figure_caption"
    if lower.startswith("table ") or lower.startswith("tbl."):
        return "table_caption"
    # Short line at top of doc likely title — handled in structure detection
    return "other"
