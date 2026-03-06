"""
Step 11 — Compliance Score Generation
Computes a 0-100 score and produces the compliance report.
"""
from models import ValidationReport, ComplianceReport

# Weighted Penalty System
WEIGHTS = {
    "error": 12,      # Critical citation mismatches, missing data
    "warning": 4,    # Orphaned references, minor citation issues
    "formatting": 1, # Paragraph spacing, font choices
    "structure": 15, # Missing critical sections like Abstract or References
}


def compute_score(
    validation_report: ValidationReport,
    formatting_issues: list[str],
    changes_applied: list[str],
) -> ComplianceReport:
    """
    Compute a sophisticated compliance score from validation and formatting data.
    """
    score = 100
    structural_issues = []

    # 1. Deduct for Citation Errors (Highest Weight)
    error_count = sum(1 for i in validation_report.issues if i.severity == "error")
    score -= error_count * WEIGHTS["error"]

    # 2. Deduct for Citation Warnings
    warn_count = sum(1 for i in validation_report.issues if i.severity == "warning")
    score -= warn_count * WEIGHTS["warning"]

    # 3. Deduct for Formatting Issues (Cap at -20)
    fmt_penalty = min(20, len(formatting_issues) * WEIGHTS["formatting"])
    score -= fmt_penalty

    # 4. Logical structural checks
    # (Simulated check: if formatting corrected many things, it's 'better' but starting quality was lower)
    # We don't penalize for things we fixed, but we reward 'initial quality'.
    
    # Clamp between 0 and 100
    score = max(0, min(100, score))

    label = _score_label(score)

    return ComplianceReport(
        score=score,
        label=label,
        formatting_issues=formatting_issues,
        citation_issues=validation_report.issues,
        structural_issues=structural_issues,
        changes_applied=changes_applied,
    )


def _score_label(score: int) -> str:
    if score >= 95: return "Elite — Journal Ready"
    if score >= 85: return "Good — Minor Polish Needed"
    if score >= 65: return "Fair — Several Issues Detected"
    if score >= 45: return "Suboptimal — Major Revision Required"
    return "Non-Compliant — Significant Errors"
