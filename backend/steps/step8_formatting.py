"""
Step 8 — Formatting Engine
Applies formatting rules to the document block list.
Returns both:
  - changes_applied: list of corrections made
  - formatting_issues: list of issues DETECTED (before fixing, used for scoring)
"""
import re
from models import FormattingRules


def apply_formatting(blocks: list[dict], rules: FormattingRules) -> tuple[list[dict], list[str], list[str]]:
    """
    Apply style rules to all blocks.
    Returns (modified_blocks, changes_applied, formatting_issues_detected).
    """
    import copy
    blocks = copy.deepcopy(blocks)
    changes_applied = []
    formatting_issues = []
    fig_count = 0
    table_count = 0
    heading_counts = [0] * 7 # Track counts for each level for numbering if needed

    for block in blocks:
        btype = block.get("block_type", "paragraph")
        text = block["text"]

        # ── Figure captions ───────────────────────────────────────────────────
        if btype == "figure_caption":
            fig_count += 1
            new_label = rules.figure_caption.replace("{n}", str(fig_count)).replace("{N}", str(fig_count))
            original = text
            # Detect wrong format BEFORE fixing
            if not text.lower().startswith(new_label.lower().split("{")[0].lower()):
                formatting_issues.append(f"Figure caption '{text[:40]}' does not match required '{new_label}' format")
            
            # Robust regex to strip existing Fig/Figure labels
            text = re.sub(r"^(Figure|Fig\.?)\s*\d+[\s.:\-–]*", "", text, flags=re.IGNORECASE).strip()
            text = f"{new_label} {text}"
            
            if text != original:
                changes_applied.append(f"Figure {fig_count} caption reformatted to '{new_label}' ({rules.style_name})")
            block["text"] = text

        # ── Table captions ────────────────────────────────────────────────────
        elif btype == "table_caption":
            table_count += 1
            label_template = rules.table_caption
            # Handle IEEE style: TABLE I (Roman)
            if "{N}" in label_template:
                num_str = to_roman(table_count) if rules.style_name.upper() == "IEEE" else str(table_count).upper()
                new_label = label_template.replace("{N}", num_str)
            else:
                new_label = label_template.replace("{n}", str(table_count))
                
            original = text
            if not text.lower().startswith("table"):
                formatting_issues.append(f"Table caption '{text[:40]}' missing required label format")
            
            # Strip existing Table labels
            text = re.sub(r"^Table\s*([0-9]+|[IVXLCDM]+)[\s.:\-–]*", "", text, flags=re.IGNORECASE).strip()
            text = f"{new_label} {text}"
            
            if text != original:
                changes_applied.append(f"Table {table_count} caption reformatted ({rules.style_name})")
            block["text"] = text

        # ── Headings ──────────────────────────────────────────────────────────
        elif btype == "heading":
            lvl = block.get("level", 1)
            level_str = str(lvl)
            heading_rule = rules.heading_levels.get(level_str)
            if heading_rule:
                original = text
                
                # Reset all counters deeper than current level
                for i in range(lvl + 1, len(heading_counts)):
                    heading_counts[i] = 0

                heading_counts[lvl] += 1

                # Apply numbering if specified
                num_prefix = ""
                if getattr(heading_rule, 'numbering_style', None):
                    style = heading_rule.numbering_style
                    count = heading_counts[lvl]
                    if style == "roman_upper":
                        num_prefix = f"{to_roman(count)}."
                    elif style == "alpha_upper":
                        num_prefix = f"{to_alpha_upper(count)}."
                    elif style == "arabic":
                        num_prefix = f"{count}."
                    elif style == "alpha_lower":
                        num_prefix = f"{to_alpha_lower(count)}."
                    
                # Backwards compatibility for old config
                elif getattr(heading_rule, 'roman_numeral', False):
                    num_prefix = f"{to_roman(heading_counts[lvl])}."

                if num_prefix:
                    # Strip existing numbering if present
                    text = re.sub(r"^([IVXLCDM]+\.|[A-Za-z]\.|(\d+\.)+)\s+", "", text).strip()
                    text = f"{num_prefix} {text}"

                if heading_rule.uppercase and text != text.upper():
                    formatting_issues.append(f"Heading '{text[:40]}' should be uppercase per {rules.style_name}")
                    text = text.upper()
                
                if text != original:
                    changes_applied.append(f"Heading '{original[:40]}' reformatted per {rules.style_name} rules")
                block["text"] = text

        # ── Abstract label normalization ──────────────────────────────────────
        elif btype == "abstract":
            block["_abstract_label"] = rules.abstract.label

        # ── Citation format consistency check ─────────────────────────────────
        elif btype == "paragraph":
            _check_citation_format_in_paragraph(text, rules, formatting_issues)

    # ── Reference ordering ────────────────────────────────────────────────────
    ref_blocks = [b for b in blocks if b.get("block_type") == "reference_list"]
    if rules.reference_order == "alphabetical" and len(ref_blocks) >= 2:
        sorted_texts = sorted([b["text"] for b in ref_blocks], key=str.lower)
        current_texts = [b["text"] for b in ref_blocks]
        if sorted_texts != current_texts:
            formatting_issues.append("References are not in correct alphabetical order")
            blocks, changed = _sort_references_alpha(blocks)
            if changed:
                changes_applied.append("References sorted alphabetically per style rules")
    elif rules.reference_order == "citation_order":
        # Handled naturally by ingestion order if not changed
        pass

    return blocks, changes_applied, formatting_issues


def to_roman(n: int) -> str:
    """Convert an integer to a Roman numeral."""
    val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    syb = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
    roman_num = ""
    i = 0
    while n > 0:
        for _ in range(n // val[i]):
            roman_num += syb[i]
            n -= val[i]
        i += 1
    return roman_num

def to_alpha_upper(n: int) -> str:
    from string import ascii_uppercase
    if n <= 0: return ""
    return ascii_uppercase[(n - 1) % 26]

def to_alpha_lower(n: int) -> str:
    from string import ascii_lowercase
    if n <= 0: return ""
    return ascii_lowercase[(n - 1) % 26]


def _check_citation_format_in_paragraph(text: str, rules: FormattingRules, issues: list):
    """Detect citation format mismatches in paragraph text."""
    style = rules.citation_style.lower()

    # If style requires numeric [N] but author-year found
    if style in ("ieee", "vancouver"):
        author_year_found = re.search(r'\([A-Z][a-z]+,?\s+\d{4}\)', text)
        if author_year_found:
            issues.append(
                f"Author-year citation '{author_year_found.group()}' found but {rules.style_name} requires numeric [N] format"
            )

    # If style requires author-year but numeric [N] found
    elif style == "apa":
        numeric_found = re.search(r'\[\d+\]', text)
        if numeric_found:
            issues.append(
                f"Numeric citation '{numeric_found.group()}' found but APA requires (Author, Year) format"
            )


def _sort_references_alpha(blocks: list[dict]) -> tuple[list[dict], bool]:
    """Sort reference_list blocks alphabetically."""
    ref_indices = [i for i, b in enumerate(blocks) if b.get("block_type") == "reference_list"]
    if len(ref_indices) < 2:
        return blocks, False
    ref_blocks = [blocks[i] for i in ref_indices]
    sorted_refs = sorted(ref_blocks, key=lambda b: b["text"].lower())
    if sorted_refs == ref_blocks:
        return blocks, False
    for i, idx in enumerate(ref_indices):
        blocks[idx] = sorted_refs[i]
    return blocks, True
