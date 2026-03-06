"""
Pydantic models — updated to carry docx_base64 for client-side download.
"""
from typing import Optional
from pydantic import BaseModel, Field


class DocBlock(BaseModel):
    index: int
    text: str
    block_type: str
    level: Optional[int] = None
    raw_style: Optional[str] = None


class CitationMatch(BaseModel):
    raw: str
    format: str
    key: str
    block_index: int


class RefEntry(BaseModel):
    index: int
    raw_text: str


class RefMetadata(BaseModel):
    ref_index: int
    raw_text: str
    authors: list[str] = []
    title: Optional[str] = None
    journal: Optional[str] = None
    year: Optional[int] = None
    doi: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    publisher: Optional[str] = None
    resolved: bool = False


class HeadingRule(BaseModel):
    bold: bool = True
    italic: bool = False
    centered: bool = False
    uppercase: bool = False
    roman_numeral: bool = False
    numbering_style: Optional[str] = None # e.g. "roman_upper", "alpha_upper", "arabic", "alpha_lower"
    italic_label: bool = False


class FormattingRules(BaseModel):
    style_name: str
    font: str = "Times New Roman"
    font_size: int = 12
    line_spacing: str = "double"
    citation_style: str = "apa"
    reference_order: str = "alphabetical"
    heading_levels: dict[str, HeadingRule] = {}
    margins: dict[str, float] = {"top": 1.0, "bottom": 1.0, "left": 1.0, "right": 1.0}
class AbstractRule(BaseModel):
    max_words: int = 250
    label: str = "Abstract"
    indent: bool = False
    italic_label: bool = False
    structured: bool = False
    inline_label: bool = False

class FormattingRules(BaseModel):
    style_name: str
    font: str = "Times New Roman"
    font_size: int = 12
    line_spacing: str = "double"
    citation_style: str = "apa"
    reference_order: str = "alphabetical"
    heading_levels: dict[str, HeadingRule] = {}
    margins: dict[str, float] = {"top": 1.0, "bottom": 1.0, "left": 1.0, "right": 1.0}
    abstract: AbstractRule = AbstractRule()
    figure_caption: str = "Figure {n}"
    table_caption: str = "Table {n}"
    doi_required: bool = True


class ValidationIssue(BaseModel):
    severity: str
    code: str
    message: str
    location: Optional[str] = None


class ValidationReport(BaseModel):
    issues: list[ValidationIssue] = []
    error_count: int = 0
    warning_count: int = 0


class ComplianceReport(BaseModel):
    score: int = 100
    label: str = "Excellent"
    formatting_issues: list[str] = []
    citation_issues: list[ValidationIssue] = []
    structural_issues: list[str] = []
    changes_applied: list[str] = []


# ─── Final pipeline result (returned as JSON to frontend) ─────────────────────
# docx_base64: the formatted DOCX encoded as base64 so the frontend can trigger
# a client-side download without a second API round-trip.

class PipelineResult(BaseModel):
    success: bool
    ai_active: bool = False
    result_id: Optional[str] = None
    original_text: str = ""
    formatted_text: str = ""
    compliance: ComplianceReport

class InternalPipelineResult(BaseModel):
    success: bool
    ai_active: bool = False
    original_text: str = ""
    formatted_text: str = ""
    compliance: ComplianceReport
    docx_bytes: Optional[bytes] = None
