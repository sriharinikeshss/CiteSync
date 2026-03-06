"""
Step 10 — Citation Consistency Validation
Cross-checks in-text citations against the reference list.
Flags: missing references, orphan references, duplicates.
"""
from models import CitationMatch, RefEntry, ValidationReport, ValidationIssue


def validate_consistency(
    in_text_citations: list[CitationMatch],
    references: list[RefEntry],
    citation_style: str = "apa",
) -> ValidationReport:
    """
    Validate that:
    1. Every in-text citation has a corresponding reference entry.
    2. Every reference entry is cited at least once in the text.
    3. No duplicate references in the reference list.
    """
    issues = []

    # Build sets of keys
    cited_keys = {c.key for c in in_text_citations}

    # For author-year styles: derive keys from raw reference text
    # For numeric styles: use numeric indices
    is_numeric = citation_style.lower() in ("ieee", "vancouver")

    if is_numeric:
        ref_keys = {str(r.index) for r in references}
        cited_numeric = {c.key for c in in_text_citations if c.format == "numeric"}

        # Missing references (cited but not in list)
        for key in cited_numeric:
            try:
                idx = int(key)
                if idx > len(references):
                    issues.append(ValidationIssue(
                        severity="error",
                        code="MISSING_REF",
                        message=f"In-text citation [{key}] has no corresponding reference entry.",
                        location=f"Citation [{key}]",
                    ))
            except ValueError:
                pass

        # Orphan references (in list but never cited)
        for ref in references:
            if str(ref.index) not in cited_numeric and cited_numeric:
                issues.append(ValidationIssue(
                    severity="warning",
                    code="ORPHAN_REF",
                    message=f"Reference [{ref.index}] is never cited in the text.",
                    location=f"Reference [{ref.index}]",
                ))

        # Author-year style: build lookup from raw reference text
    else:
        ref_text_block = " ".join(r.raw_text.lower() for r in references)

        for cit in in_text_citations:
            if cit.format == "numeric":
                issues.append(ValidationIssue(
                    severity="warning",
                    code="STYLE_MISMATCH",
                    message=f"Numeric citation '{cit.raw}' found but style '{citation_style}' requires author-year.",
                    location=f"Text block {cit.block_index}",
                ))
                continue
                
            author_part = cit.key.rstrip("0123456789")
            year_part = cit.key[len(author_part):]
            if author_part not in ref_text_block or year_part not in ref_text_block:
                issues.append(ValidationIssue(
                    severity="error",
                    code="MISSING_REF",
                    message=f"In-text citation '{cit.raw}' has no matching reference entry.",
                    location=f"Text block {cit.block_index}",
                ))

    # Duplicate reference detection
    seen_texts = {}
    for ref in references:
        normalized = ref.raw_text.strip().lower()[:100]
        if normalized in seen_texts:
            issues.append(ValidationIssue(
                severity="warning",
                code="DUPLICATE_REF",
                message=f"Possible duplicate reference at position {ref.index} and {seen_texts[normalized]}.",
                location=f"Reference {ref.index}",
            ))
        else:
            seen_texts[normalized] = ref.index

    errors = sum(1 for i in issues if i.severity == "error")
    warnings = sum(1 for i in issues if i.severity == "warning")

    return ValidationReport(issues=issues, error_count=errors, warning_count=warnings)
