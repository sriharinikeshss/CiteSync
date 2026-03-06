"""
CiteSync — Pipeline Orchestrator (updated)
Returns PipelineResult with docx_base64 for client-side download.
step8 now returns 3 values: blocks, changes_applied, formatting_issues.
"""
import sys
import os
import base64
sys.path.insert(0, os.path.dirname(__file__))

from steps.step1_ingestion import ingest
from steps.step2_markdown_ir import to_markdown
from steps.step3_structure import detect_structure
from steps.step4_citations import detect_citations
from steps.step5_references import extract_references
from steps.step6_metadata import resolve_metadata
from steps.step7_rules import load_rules
from steps.step8_formatting import apply_formatting
from steps.step9_csl_render import render_citations
from steps.step10_validation import validate_consistency
from steps.step11_scoring import compute_score
from steps.step12_compile import compile_docx
from models import PipelineResult, ComplianceReport, InternalPipelineResult, CitationMatch


def run_pipeline(
    file_bytes: bytes,
    filename: str,
    style: str = "APA",
    custom_guidelines: str = "",
) -> PipelineResult:
    print(f"\n{'='*60}")
    print(f"  CiteSync | File: {filename} | Style: {style}")
    print(f"{'='*60}\n")
    
    from ai_client import _get_client
    ai_active = _get_client() is not None

    try:
        # Step 1 — Ingestion
        print("[Step 1] Parsing document...")
        ingested = ingest(file_bytes, filename)
        blocks = ingested["blocks"]
        original_text = ingested["raw_text"]

        # Step 2 — Markdown IR
        print("[Step 2] Building Markdown IR...")

        # Step 3 — Structure Detection
        print("[Step 3] Detecting structure...")
        blocks = detect_structure(blocks)

        # Step 4 — Citation Detection
        print("[Step 4] Extracting citations...")
        in_text_citations = detect_citations(blocks)
        print(f"         → {len(in_text_citations)} unique citations found")

        # Step 5 — Reference Extraction
        print("[Step 5] Extracting references...")
        references = extract_references(blocks)
        print(f"         → {len(references)} reference entries")

        # Step 6 — Metadata Resolution
        print("[Step 6] Resolving metadata (CrossRef/OpenAlex)...")
        metadata_list = resolve_metadata(references)
        resolved = sum(1 for m in metadata_list if m.resolved)
        print(f"         → {resolved}/{len(metadata_list)} resolved")

        # Step 7 — Rule Loading
        print("[Step 7] Loading formatting rules...")
        rules = load_rules(style, custom_guidelines)
        print(f"         → {rules.style_name} | {rules.font} {rules.font_size}pt {rules.line_spacing}-spaced")

        # Step 8 — Formatting Engine (now returns 3 values)
        print("[Step 8] Applying formatting engine...")
        blocks, changes_applied, formatting_issues = apply_formatting(blocks, rules)
        print(f"         → {len(changes_applied)} changes | {len(formatting_issues)} issues detected")

        # Step 9 — Citation Rendering
        print("[Step 9] Rendering citations (CSL)...")
        rendered = render_citations(metadata_list, rules.citation_style)
        bibliography = rendered.get("bibliography", [])
        in_text_map = rendered.get("in_text", {})

        # Step 9.5 — IN-TEXT REPLACEMENT
        blocks = replace_in_text_citations(blocks, in_text_map, in_text_citations)

        # Step 9.6 — BIBLIOGRAPHY INJECTION
        blocks = insert_rendered_bibliography(blocks, bibliography)

        # Step 9.7 — BLOCK DEDUPLICATION
        blocks = deduplicate_blocks(blocks)
        
        bibliography = [] # Cleared because it is now inline in blocks

        # Step 10 — Consistency Validation
        print("[Step 10] Validating citation consistency...")
        validation = validate_consistency(in_text_citations, references, rules.citation_style)
        print(f"          → errors: {validation.error_count} | warnings: {validation.warning_count}")

        # Step 11 — Compliance Scoring (now uses formatting_issues too)
        print("[Step 11] Computing compliance score...")
        compliance = compute_score(
            validation_report=validation,
            formatting_issues=formatting_issues,
            changes_applied=changes_applied,
        )
        print(f"          → Score: {compliance.score}/100 ({compliance.label})")

        # Step 12 — DOCX Compilation
        print("[Step 12] Compiling formatted DOCX...")
        docx_bytes = compile_docx(blocks, rules, bibliography)
        docx_base64 = base64.b64encode(docx_bytes).decode("utf-8")
        print(f"          → {len(docx_bytes):,} bytes")

        formatted_text = to_markdown(blocks)

        print(f"\n{'='*60}")
        print(f"  Done! Score: {compliance.score}/100")
        print(f"{'='*60}\n")

        return PipelineResult(
            success=True,
            ai_active=ai_active,
            original_text=original_text,
            formatted_text=formatted_text,
            compliance=compliance,
            docx_base64=docx_base64,
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return PipelineResult(
            success=False,
            ai_active=False,
            compliance=ComplianceReport(
                score=0,
                label="Pipeline Error",
                structural_issues=[str(e)],
            ),
        )


def replace_in_text_citations(
    blocks: list[dict], 
    in_text_map: dict, 
    detected_citations: list[CitationMatch]
) -> list[dict]:
    """
    Replace raw citation text in blocks with professionally formatted CSL strings.
    Uses the detected CitationMatch objects for precise replacement of any original format.
    """
    import re
    import copy
    
    if not in_text_map or not detected_citations:
        return blocks

    blocks = copy.deepcopy(blocks)

    # Group matches by block index for efficient processing
    matches_by_block = {}
    for match in detected_citations:
        idx = match.block_index
        if idx not in matches_by_block:
            matches_by_block[idx] = []
        matches_by_block[idx].append(match)

    for idx, block_matches in matches_by_block.items():
        if idx >= len(blocks):
            continue
            
        block = blocks[idx]
        text = block["text"]
        
        # Sort matches in reverse order of occurrence to avoid offset shifts
        # (Though we use replace, reverse sorting helps if we were doing slice insertion)
        # For a truly robust version, we'd use regex with lookaheads or a safer replace strategy.
        # We'll use a unique replacement strategy to avoid nested replacement issues.
        
        # Sort keys by length descending to avoid partial matches
        sorted_block_matches = sorted(block_matches, key=lambda m: len(m.raw), reverse=True)
        
        for match in sorted_block_matches:
            rendered = in_text_map.get(match.key)
            if rendered:
                # We use re.escape and replace only the specific raw string found
                # To be even safer, we could use character offsets if they were stored precisely.
                # For now, a targeted literal replacement of the detected 'raw' string is much 
                # better than the previous global key-based approach.
                pattern = re.escape(match.raw)
                text = re.sub(pattern, rendered, text, count=1)
        
        block["text"] = text
        
    return blocks


def insert_rendered_bibliography(blocks: list[dict], bibliography: list[str]) -> list[dict]:
    """
    Replace raw reference_list blocks with the rendered bibliography entries.
    Ensures that both DOCX and Markdown exports contain the finalized citations.
    """
    if not bibliography:
        return blocks
        
    new_blocks = []
    in_ref_section = False
    inserted_bib = False
    
    for block in blocks:
        btype = block.get("block_type", "paragraph")
        text_lower = block.get("text", "").lower().strip()
        
        # Detect the start of the reference section
        is_ref_heading = False
        ref_keywords = ("references", "bibliography", "works cited", "literature cited")
        if btype == "heading" and any(k in text_lower for k in ref_keywords):
            is_ref_heading = True
        elif len(text_lower) < 25 and any(text_lower == k for k in ref_keywords):
            is_ref_heading = True
            
        if is_ref_heading:
            in_ref_section = True
            new_blocks.append(block)  # Keep the (already formatted) heading
            
            if not inserted_bib:
                for entry in bibliography:
                    new_blocks.append({"block_type": "reference_list", "text": entry})
                inserted_bib = True
            continue
            
        if in_ref_section:
            # Check if we hit a new major section (like Appendix)
            if btype == "heading" and block.get("level") == 1:
                in_ref_section = False
                new_blocks.append(block)
            else:
                # We are inside the raw references section; drop the original unformatted blocks
                continue
        else:
            # Not in the reference section. 
            if btype == "reference_list":
                if not inserted_bib:
                    for entry in bibliography:
                        new_blocks.append({"block_type": "reference_list", "text": entry})
                    inserted_bib = True
                # Skip original raw reference blocks
            else:
                new_blocks.append(block)
                
    # Fallback if no reference section or reference_list blocks were found
    if not inserted_bib:
        new_blocks.append({"block_type": "heading", "level": 1, "text": "References"})
        for entry in bibliography:
            new_blocks.append({"block_type": "reference_list", "text": entry})
            
    return new_blocks


def deduplicate_blocks(blocks: list[dict]) -> list[dict]:
    """
    Remove adjacent duplicate blocks and strip out duplicate 'References' headings.
    """
    if not blocks:
        return blocks
        
    unique_blocks = []
    seen_ref_heading = False
    ref_keywords = ("references", "bibliography", "works cited", "literature cited")
    
    for block in blocks:
        text = block.get("text", "").strip()
        btype = block.get("block_type", "paragraph")
        text_lower = text.lower()
        
        if not text:
            unique_blocks.append(block)
            continue
            
        # Avoid adjacent exact duplicates
        if unique_blocks and unique_blocks[-1].get("text", "").strip() == text:
            continue
            
        # Prevent multiple "References" headings
        is_ref_heading = False
        if btype == "heading" and any(k in text_lower for k in ref_keywords):
            is_ref_heading = True
        elif any(text_lower == k for k in ref_keywords) and len(text_lower) < 25:
             # Catch stray "References" paragraphs
             is_ref_heading = True
            
        if is_ref_heading:
            if seen_ref_heading:
                continue
            seen_ref_heading = True
            
        unique_blocks.append(block)
        
    return unique_blocks


def _execute_steps(
    file_bytes: bytes,
    filename: str,
    style: str = "APA",
    custom_guidelines: str = "",
) -> dict:
    """Helper to execute pipeline steps and return data for InternalPipelineResult."""
    # Step 1 — Ingestion
    ingested = ingest(file_bytes, filename)
    blocks = ingested["blocks"]
    original_text = ingested["raw_text"]

    # Step 3 — Structure Detection
    blocks = detect_structure(blocks)

    # Step 4 — Citation Detection
    in_text_citations = detect_citations(blocks)

    # Step 5 — Reference Extraction
    references = extract_references(blocks)

    # Step 6 — Metadata Resolution
    metadata_list = resolve_metadata(references)

    # Step 7 — Rule Loading
    rules = load_rules(style, custom_guidelines)

    # Step 8 — Formatting Engine
    blocks, changes_applied, formatting_issues = apply_formatting(blocks, rules)

    # Step 9 — Citation Rendering
    rendered = render_citations(metadata_list, rules.citation_style)
    bibliography = rendered.get("bibliography", [])
    in_text_map = rendered.get("in_text", {})

    # Step 9.5 — IN-TEXT REPLACEMENT (The missing architectural link)
    blocks = replace_in_text_citations(blocks, in_text_map, in_text_citations)

    # Step 9.6 — BIBLIOGRAPHY INJECTION
    blocks = insert_rendered_bibliography(blocks, bibliography)

    # Step 9.7 — BLOCK DEDUPLICATION
    blocks = deduplicate_blocks(blocks)
    
    # We clear the bibliography list because it's now officially IN the `blocks` list.
    bibliography = []

    # Step 10 — Consistency Validation
    validation = validate_consistency(in_text_citations, references, rules.citation_style)

    # Step 11 — Compliance Scoring
    compliance = compute_score(
        validation_report=validation,
        formatting_issues=formatting_issues,
        changes_applied=changes_applied,
    )

    # Step 12 — DOCX Compilation
    docx_bytes = compile_docx(blocks, rules, bibliography)

    formatted_text = to_markdown(blocks)

    return {
        "original_text": original_text,
        "formatted_text": formatted_text,
        "compliance": compliance,
        "docx_bytes": docx_bytes,
    }


def _run_pipeline_internal(
    file_bytes: bytes,
    filename: str,
    style: str = "APA",
    custom_guidelines: str = "",
) -> InternalPipelineResult:
    """
    Run the full 12-step pipeline.
    Returns InternalPipelineResult that includes docx_bytes — used by /download.
    NOT JSON-serialized directly; bytes are streamed as binary response.
    """
    from ai_client import _get_client
    ai_active = _get_client() is not None

    try:
        data = _execute_steps(file_bytes, filename, style, custom_guidelines)
        return InternalPipelineResult(
            success=True,
            ai_active=ai_active,
            original_text=data["original_text"],
            formatted_text=data["formatted_text"],
            compliance=data["compliance"],
            docx_bytes=data["docx_bytes"],
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return InternalPipelineResult(
            success=False,
            ai_active=False,
            compliance=ComplianceReport(
                score=0,
                label="Pipeline Error",
                structural_issues=[str(e)],
            ),
            docx_bytes=None,
        )
