"""
Step 7 — Journal Rule Extraction
Loads predefined style JSON configs or calls Gemini to interpret custom guidelines.
"""
import json
import os
from models import FormattingRules, HeadingRule, AbstractRule
from ai_client import interpret_guidelines

STYLES_DIR = os.path.join(os.path.dirname(__file__), "..", "styles")
SUPPORTED_STYLES = {"APA", "IEEE", "Vancouver"}


def load_rules(style: str, custom_guidelines: str = "") -> FormattingRules:
    """
    Return a FormattingRules object for the given style.
    - style: 'APA' | 'IEEE' | 'Vancouver' | 'Custom'
    - custom_guidelines: raw text from user (only used when style='Custom')
    """
    if style.upper() in SUPPORTED_STYLES:
        return _load_predefined(style.upper())
    else:
        return _load_custom(custom_guidelines)


def _load_predefined(style: str) -> FormattingRules:
    """Load from the bundled JSON style file."""
    path = os.path.join(STYLES_DIR, f"{style.lower()}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Style file not found: {path}")

    with open(path, "r") as f:
        data = json.load(f)

    # Convert heading level dicts to HeadingRule objects
    heading_levels = {}
    for k, v in data.get("heading_levels", {}).items():
        heading_levels[k] = HeadingRule(**v)

    return FormattingRules(
        style_name=data["style_name"],
        font=data.get("font", "Times New Roman"),
        font_size=data.get("font_size", 12),
        line_spacing=data.get("line_spacing", "double"),
        citation_style=data.get("citation_style", "apa"),
        reference_order=data.get("reference_order", "alphabetical"),
        heading_levels=heading_levels,
        margins=data.get("margins", {"top": 1.0, "bottom": 1.0, "left": 1.0, "right": 1.0}),
        abstract=AbstractRule(**data.get("abstract", {})),
        figure_caption=data.get("figure_caption", "Figure {n}"),
        table_caption=data.get("table_caption", "Table {n}"),
        doi_required=data.get("doi_required", True),
    )


def _load_custom(custom_guidelines: str) -> FormattingRules:
    """Use Gemini to parse custom guideline text into FormattingRules."""
    if not custom_guidelines.strip():
        # Fallback to APA if no guidelines provided
        return _load_predefined("APA")

    parsed = interpret_guidelines(custom_guidelines)

    return FormattingRules(
        style_name=parsed.get("style_name", "Custom"),
        font=parsed.get("font", "Times New Roman"),
        font_size=parsed.get("font_size", 12),
        line_spacing=parsed.get("line_spacing", "double"),
        citation_style=parsed.get("citation_style", "apa"),
        reference_order=parsed.get("reference_order", "alphabetical"),
    )
