# Product Requirements Document (PRD)

## Project: CiteSync -- AI Manuscript Formatting Engine

### 1. Elevator Pitch
CiteSync is an AI-assisted manuscript formatting system designed
to automatically convert academic research papers into journal-compliant
formats (e.g., APA, IEEE, Vancouver). The system uses a **hybrid
neuro-symbolic architecture** where AI models handle semantic
understanding (structure detection and rule interpretation), while
deterministic code ensures precise formatting, citation rendering, and
document generation.

The product aims to reduce the time researchers spend manually
reformatting manuscripts and help ensure submission-ready documents.

------------------------------------------------------------------------

# 2. Problem Statement

Academic journals require strict formatting standards covering headings,
citations, references, figure captions, spacing, margins, and structure.
Researchers often spend **hours manually reformatting manuscripts**, and
formatting errors frequently cause desk rejections before peer review.

Existing tools either: - rely on rigid templates that break when
documents deviate from expected structure, or - rely entirely on LLM
rewriting, which causes hallucinations, missing content, and formatting
errors.

The goal is to build a **robust AI-assisted system** that automatically
reformats manuscripts while preserving original content integrity.

------------------------------------------------------------------------

# 3. Product Goals

### Primary Goals

-   Automatically format research manuscripts according to journal
    guidelines
-   Detect document structure automatically
-   Ensure citation--reference consistency
-   Generate a submission-ready DOCX output

### Secondary Goals

-   Provide formatting compliance scoring
-   Show explainable corrections
-   Support multiple journal styles

------------------------------------------------------------------------

# 4. Target Users

-   Academic researchers
-   Graduate students
-   Journal authors
-   Research labs
-   Universities

------------------------------------------------------------------------

# 5. Key Features

### 5.1 File Upload

Users can upload manuscripts in formats such as: - DOCX - PDF - TXT -
LaTeX (optional)

### 5.2 Automatic Structure Detection

The system detects document sections including: - Title - Authors -
Abstract - Headings - Paragraphs - Figures - Tables - References

Hybrid detection approach: - Rule-based heuristics - LLM-assisted
classification

### 5.3 Citation Extraction

The system automatically detects in-text citations using pattern
recognition.

Examples detected: - (Smith, 2020) - \[12\] - Smith et al. (2021)

### 5.4 Reference Extraction

The reference list is identified and split into individual entries.

Each reference is stored as structured data for later processing.

### 5.5 Reference Metadata Resolution

The system attempts to retrieve authoritative metadata using scholarly
APIs:

-   CrossRef API
-   OpenAlex API

Retrieved metadata includes: - authors - title - year - journal - DOI

### 5.6 Journal Rule Interpretation

Two rule modes:

**Mode 1 --- Predefined Styles** - APA - IEEE - Vancouver

**Mode 2 --- Custom Guidelines** User uploads journal guideline text or
PDF.\
An LLM converts the guideline into a structured rule JSON.

Example rule schema:

``` json
{
  "font": "Times New Roman",
  "font_size": 12,
  "line_spacing": "double",
  "citation_style": "APA",
  "reference_order": "alphabetical"
}
```

------------------------------------------------------------------------

# 6. Core System Pipeline

The system operates as a 12-step pipeline.

### Step 1 --- File Ingestion

Convert uploaded manuscript into machine-readable text.

Tools: - python-docx - pdfplumber - pandoc

Output: parsed text blocks.

### Step 2 --- Markdown Intermediate Representation

Convert documents into **Markdown as an intermediate format**.

This simplifies processing compared to raw DOCX structures.

DOCX → Markdown → Processing → DOCX

### Step 3 --- Structure Detection

Identify sections like abstract, introduction, methods, results, etc.

Methods used: - keyword heuristics - LLM classification

### Step 4 --- Citation Detection

Use regex patterns to detect in-text citations.

Example regex patterns:

    \((.*?)\d{4}\)
    \[\d+\]

### Step 5 --- Reference Extraction

Locate the references section and split entries into individual
references.

### Step 6 --- Reference Metadata Resolution

Query CrossRef/OpenAlex APIs to retrieve structured citation metadata.

### Step 7 --- Journal Rule Extraction

Load predefined style rules or interpret uploaded guideline documents
using an LLM.

### Step 8 --- Formatting Engine

Apply style rules to document structure.

Formatting operations include:

-   heading normalization
-   spacing adjustments
-   margin alignment
-   figure caption formatting

### Step 9 --- Citation Rendering

Use deterministic citation rendering via **Citation Style Language
(CSL)** processors.

Libraries: - citeproc-py

### Step 10 --- Citation Consistency Validation

Checks performed:

-   every citation has a reference
-   every reference is cited
-   duplicate references detected

Errors are recorded.

### Step 11 --- Compliance Score Generation

Generate formatting score.

Example output:

    Formatting Score: 92%

    Errors:
    Missing reference for citation [14]

    Warnings:
    Heading level mismatch

### Step 12 --- Document Compilation

The final formatted manuscript is generated.

Tools: - Pandoc - python-docx

Output:

    formatted_manuscript.docx

------------------------------------------------------------------------

# 7. User Interface

### 7.1 Upload Interface

Users upload manuscript and select formatting style.

### 7.2 Compliance Dashboard

Display formatting score and detected issues.

Example:

    Compliance Score: 88%
    Headings ✔
    Citations ✔
    References ⚠
    Figures ✔

### 7.3 Before / After Preview

Highlight changes made by the formatting engine.

------------------------------------------------------------------------

# 8. Tech Stack

### Backend

-   Python
-   FastAPI

### AI

-   OpenAI / local LLM
-   LangChain (optional)

### Parsing

-   Pandoc
-   python-docx
-   pdfplumber

### Citation Engine

-   citeproc-py
-   CrossRef API
-   OpenAlex API

### Frontend

-   Next.js
-   TailwindCSS

------------------------------------------------------------------------

# 9. System Architecture

Pipeline architecture:

    User Upload
        ↓
    Document Parser
        ↓
    Markdown Conversion
        ↓
    Structure Detection
        ↓
    Citation Extraction
        ↓
    Reference Metadata Resolution
        ↓
    Rule Interpretation
        ↓
    Formatting Engine
        ↓
    Citation Rendering
        ↓
    Consistency Validation
        ↓
    Compliance Scoring
        ↓
    Document Compilation
        ↓
    Download Output

------------------------------------------------------------------------

# 10. Success Metrics

-   Formatting accuracy
-   Citation-reference consistency rate
-   Compliance score improvement
-   Processing time per manuscript
-   User satisfaction

------------------------------------------------------------------------

# 11. Demo Scenario (Hackathon)

Demo flow:

1.  Upload messy research paper
2.  Select APA formatting
3.  System analyzes manuscript
4.  Compliance score generated
5.  Corrections applied
6.  Download formatted DOCX

------------------------------------------------------------------------

# 12. Future Improvements

-   Support for more journal templates
-   Real-time formatting suggestions
-   Google Docs / Overleaf integrations
-   Figure/table formatting automation
-   Dataset creation for training models

------------------------------------------------------------------------

# End of PRD
