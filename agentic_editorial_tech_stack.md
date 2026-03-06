# Tech Stack -- CiteSync (Hackathon Version)

## Overview

This project implements an **AI-assisted manuscript formatting system**
using a hybrid neuro-symbolic architecture.\
AI models are used only for semantic understanding tasks (structure
detection and guideline interpretation), while deterministic code
handles formatting, citation rendering, and validation to ensure
precision.

The stack prioritizes: - **Zero cost (\$0 APIs)** - **Fast
implementation** - **Strong Python ecosystem** - **Reliability for
hackathon demos**

------------------------------------------------------------------------

# Core Architecture

User Upload\
↓\
Document Parsing\
↓\
Structure Detection\
↓\
Citation Extraction\
↓\
Reference Metadata Resolution\
↓\
Guideline Interpretation\
↓\
Formatting Engine\
↓\
Citation Rendering\
↓\
Consistency Validation\
↓\
Compliance Score Generation\
↓\
DOCX Output

------------------------------------------------------------------------

# Backend

## Language

**Python**

Reason: - Best ecosystem for NLP and document processing - Rapid
prototyping - Strong open-source library support

------------------------------------------------------------------------

## API Framework

**FastAPI**

Advantages: - High performance async API - Automatic API documentation
(Swagger) - Simple integration with Python processing pipeline

------------------------------------------------------------------------

# Document Processing

## Document Parsing

**docling (IBM)**

Purpose: - Convert PDF/DOCX → structured JSON - Automatically detects
headings, paragraphs, tables

Alternative: - Unstructured.io

------------------------------------------------------------------------

## DOCX Generation

**python-docx**

Used for: - Creating formatted manuscript output - Applying fonts,
spacing, headings, and layout

------------------------------------------------------------------------

# Citation Engine

## Citation Style Rendering

**citeproc-py**

Purpose: - Implements Citation Style Language (CSL) - Supports 10,000+
citation styles

Examples: - APA - IEEE - Vancouver - Chicago

Benefits: - Deterministic formatting - No LLM hallucinations

------------------------------------------------------------------------

# Research Metadata APIs

## CrossRef API

Free scholarly metadata API.

Provides: - authors - title - journal - year - DOI

------------------------------------------------------------------------

## OpenAlex API

Open academic knowledge graph.

Provides: - paper metadata - author details - citation networks

Both APIs are: - Completely free - No credit card required

------------------------------------------------------------------------

# AI Layer (Free)

AI is used only for tasks requiring semantic understanding.

## Guideline Interpretation

**Gemini 1.5 Flash (Google AI Studio Free Tier)**

Used for: - Reading journal formatting guidelines - Converting guideline
text → structured JSON rules

Advantages: - Large context window - Free tier available - Handles long
guideline documents

------------------------------------------------------------------------

## Optional Local AI (Privacy Mode)

If internet access is unreliable or privacy is required:

**Ollama + Llama 3 (8B)**

Advantages: - Runs locally - No API costs - Fully offline processing

------------------------------------------------------------------------

# NLP / Text Processing

## spaCy

Used for: - sentence segmentation - tokenization - lightweight NLP
utilities

------------------------------------------------------------------------

## Regex (Python re library)

Used for: - citation detection - reference parsing - heading detection

Examples detected: - (Smith, 2020) - \[12\] - Smith et al., 2021

Regex handles most academic citation formats reliably.

------------------------------------------------------------------------

# Frontend

## Recommended Option (Fastest Hackathon Build)

**Streamlit**

Advantages: - Pure Python UI - Minimal frontend development required -
Fast prototyping

UI Components: - File uploader - Style selector - Format button -
Compliance score display - Download button

------------------------------------------------------------------------

## Alternative Option (Advanced UI)

**Next.js + Tailwind CSS**

Used for: - modern UI - interactive dashboards - diff viewer

------------------------------------------------------------------------

# Visualization

## Compliance Dashboard

Libraries: - Chart.js (Next.js) - Streamlit metrics and progress bars

Displays: - formatting score - citation correctness - structural
compliance

------------------------------------------------------------------------

# Storage

## Local Cache

Use: - JSON files or - SQLite

Purpose: - cache CrossRef/OpenAlex responses - avoid API rate limits

------------------------------------------------------------------------

# Deployment

## Backend Hosting

-   Render (free tier)

## Frontend Hosting

-   Vercel or
-   Streamlit Community Cloud

Both provide free deployment suitable for hackathon demos.

------------------------------------------------------------------------

# Final Tech Stack Summary

### Backend

-   Python
-   FastAPI
-   docling
-   python-docx
-   citeproc-py
-   spaCy

### AI

-   Gemini 1.5 Flash (free tier)
-   Optional: Ollama + Llama 3

### APIs

-   CrossRef API
-   OpenAlex API

### Frontend

-   Streamlit (recommended) or
-   Next.js + Tailwind CSS

### Storage

-   JSON cache
-   SQLite

### Deployment

-   Render
-   Vercel
-   Streamlit Cloud

------------------------------------------------------------------------

# Design Philosophy

1.  Use **AI only where necessary**
2.  Use **deterministic engines for formatting**
3.  Prefer **free and open tools**
4.  Ensure **stable demo performance**
5.  Build a **modular pipeline aligned with the 12-step architecture**

------------------------------------------------------------------------

# End of Tech Stack Document
