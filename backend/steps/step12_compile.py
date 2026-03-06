"""
Step 12 — Document Compilation
Reconstructs the final formatted DOCX from the processed block list
and formatting rules using python-docx.
"""
import io
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from models import FormattingRules

LINE_SPACING_MAP = {
    "single": 1.0,
    "1.5": 1.5,
    "double": 2.0,
}


def compile_docx(
    blocks: list[dict],
    rules: FormattingRules,
    bibliography: list[str],
) -> bytes:
    """
    Build and return a DOCX file bytes object from processed blocks.
    """
    doc = Document()

    # ── Page margins ──────────────────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin = Inches(rules.margins.get("top", 1.0))
        section.bottom_margin = Inches(rules.margins.get("bottom", 1.0))
        section.left_margin = Inches(rules.margins.get("left", 1.0))
        section.right_margin = Inches(rules.margins.get("right", 1.0))

    # ── Default paragraph style ───────────────────────────────────────────────
    normal_style = doc.styles["Normal"]
    normal_style.font.name = rules.font
    normal_style.font.size = Pt(rules.font_size)

    line_space = LINE_SPACING_MAP.get(rules.line_spacing, 2.0)

    # ── Write each block ──────────────────────────────────────────────────────
    in_abstract_section = False
    in_refs_section = False

    for block in blocks:
        btype = block.get("block_type", "paragraph")
        text = block.get("text", "").strip()
        if not text:
            continue

        if btype == "title":
            p = doc.add_heading(text, level=0)
            _set_font(p, rules.font, rules.font_size + 4, bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        elif btype == "authors":
            p = doc.add_paragraph(text)
            _set_font(p, rules.font, rules.font_size, bold=False)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        elif btype == "abstract":
            is_inline = getattr(rules.abstract, "inline_label", False)
            
            p = None
            if not in_abstract_section:
                label = block.get("_abstract_label", rules.abstract.label) or "Abstract"
                if not is_inline:
                    p = doc.add_heading(label, level=1)
                    _set_font(p, rules.font, rules.font_size + 1, bold=True)
                in_abstract_section = True
            
            clean_text = text
            if clean_text.lower().startswith("abstract\n") or clean_text.lower().startswith("summary\n"):
                clean_text = clean_text.split("\n", 1)[1].strip()
            elif clean_text.lower().strip() in ("abstract", "summary"):
                clean_text = ""
                
            if clean_text:
                if is_inline and not p:
                    # Inject label inline with the first paragraph
                    p = doc.add_paragraph()
                    label_run = p.add_run(f"{rules.abstract.label} ")
                    label_run.font.bold = True
                    label_run.font.italic = getattr(rules.abstract, "italic_label", False)
                    label_run.font.name = rules.font
                    label_run.font.size = Pt(rules.font_size)
                    p.add_run(clean_text)
                else:
                    p = doc.add_paragraph(clean_text)
                    
                _set_font(p, rules.font, rules.font_size)
                _set_spacing(p, line_space)

        elif btype == "heading":
            level = block.get("level", 1)
            level = max(1, min(9, int(level)))
            # Detect if this heading IS the references heading
            ref_keywords = ("references", "bibliography", "works cited", "literature cited")
            if any(k in text.lower() for k in ref_keywords):
                in_refs_section = True
            p = doc.add_heading(text, level=level)
            _style_heading(p, level, rules)

        elif btype == "figure_caption":
            p = doc.add_paragraph(text)
            _set_font(p, rules.font, rules.font_size - 1, italic=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        elif btype == "table_caption":
            p = doc.add_paragraph(text)
            _set_font(p, rules.font, rules.font_size - 1, bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        elif btype == "reference_list":
            if not in_refs_section:
                # Only write a "References" heading if no heading block already did
                p = doc.add_heading("References", level=1)
                _set_font(p, rules.font, rules.font_size + 1, bold=True)
                in_refs_section = True

            # Skip writing the text if it's just the bare word "References"
            if text.lower().strip() not in ref_keywords:
                p = doc.add_paragraph(text)
                _set_font(p, rules.font, rules.font_size)
                _set_spacing(p, 1.0)

        else:
            p = doc.add_paragraph(text)
            _set_font(p, rules.font, rules.font_size)
            _set_spacing(p, line_space)

    # ── Write rendered bibliography (if we resolved metadata) ─────────────────
    if bibliography and not in_refs_section:
        doc.add_heading("References", level=1)
        for entry in bibliography:
            p = doc.add_paragraph(entry)
            _set_font(p, rules.font, rules.font_size)
            _set_spacing(p, 1.0)

    # ── Serialize to bytes ────────────────────────────────────────────────────
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


# ── Helpers ───────────────────────────────────────────────────────────────────

def _set_font(paragraph, font_name: str, size: float, bold: bool = False, italic: bool = False):
    for run in paragraph.runs:
        run.font.name = font_name
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
    # Also set the paragraph's own font
    paragraph.style.font.name = font_name if paragraph.style else None


def _set_spacing(paragraph, line_spacing: float):
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    pPr = paragraph._p.get_or_add_pPr()
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:line"), str(int(line_spacing * 240)))
    spacing.set(qn("w:lineRule"), "auto")
    pPr.append(spacing)


def _style_heading(paragraph, level: int, rules: FormattingRules):
    rule = rules.heading_levels.get(str(level))
    if not rule:
        return
    for run in paragraph.runs:
        run.font.name = rules.font
        run.font.size = Pt(max(10, rules.font_size + 2 - level))
        run.font.bold = rule.bold
        run.font.italic = rule.italic
    if rule.centered:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
