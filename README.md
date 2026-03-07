<div align="center">

# CiteSync 📑✨

**AI-Assisted Academic Manuscript Formatter & Citation Synchronizer**

[![Next.js](https://img.shields.io/badge/Next.js-16.1-black?logo=next.js)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19-blue?logo=react)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-00a393?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://python.org)
[![Mistral AI](https://img.shields.io/badge/Mistral_AI-Nemo-F87171?logo=artificial-intelligence)](https://mistral.ai/)

[Demo / Documentation] • [Report Bug] • [Request Feature]

</div>


## ⚡ The Problem
Preparing an academic manuscript for submission is tedious. Different journals require different heading structures, citation layouts (e.g., APA vs IEEE vs Vancouver), and perfectly formatted bibliographies. Researchers spend hours manually tweaking their `.docx` files instead of focusing on their science.

## 💡 The Solution
**CiteSync** is an intelligent document processing pipeline that eliminates the friction of academic journal submissions. It takes raw, messy manuscript drafts and uses a **hybrid AI-heuristic engine** to automatically restructure headings, render in-text citations, and generate a fully compliant bibliography.

<br/>

## 🚀 Key Features

- **Format Agnostic Input:** Upload `.docx`, `.pdf`, or `.txt` manuscripts.
- **Multiple Citation Styles:** Instantly convert entire documents between **APA**, **IEEE**, and **Vancouver** guidelines.
- **AI-Powered Semantic Parsing:** Uses `open-mistral-nemo` to intelligently map unstructured, human-written text blocks to strict journal layouts.
- **Strict Anti-Hallucination Guards:** Employs a zero-trust policy for LLMs and fuzzy APIs. Metadata is strongly verified against the original manuscript using tokenized author-title cross-checks to mathematically guarantee that zero fabricated papers are ever inserted into the bibliography.
- **Parallel Metadata Resolution:** Automatically cross-references and repairs broken or incomplete bibliography entries by querying the **CrossRef** and **OpenAlex** academic databases via concurrent thread-pooling for lightning-fast lookups.
- **Rule-Based DOCX Compilation:** Leverages `citeproc-py` with official CSL (Citation Style Language) files for precise citation rendering before exporting directly to `.docx`.
- **Intelligent Compliance Dashboard:** Computes a strict 0-100 score prioritizing citation accuracy while capping formatting penalties to prevent unfairly punishing messy drafts. Generates an interactive Issue Ledger explaining exactly what citations, headings, or references were autocorrected.

<br/>

## 📁 Project Structure

The repository is modularized into two distinct applications:

```text
paperpal/
├── frontend/                 # Next.js React Application
│   ├── src/app/              # Next.js App Router (layout, global CSS)
│   │   ├── page.tsx          # Main Hero Landing & Stage Orchestrator
│   │   └── globals.css       # Tailwind & Custom SaaS Theming
│   ├── src/components/       # Reusable React UI Components
│   │   ├── UploadPanel.tsx   # File dropzone & formatter config
│   │   ├── ProcessingLog.tsx # Animated pipeline terminal output
│   │   ├── DiffViewer.tsx    # split-pane before/after text diffing
│   │   ├── ComplianceDashboard.tsx # AI scoring matrix
│   │   └── IssueLedger.tsx   # Warning/Correction logs
│   └── package.json          # Node dependencies
│
├── backend/                  # FastAPI Python Application
│   ├── main.py               # API Entry Point & /format route
│   ├── pipeline.py           # Core 12-Step Orchestrator
│   ├── models.py             # Pydantic schemas for data validation
│   ├── ai_client.py          # Mistral LLM client
│   ├── steps/                # The 12 Deterministic Pipeline Steps
│   │   ├── step1_ingestion.py   # docx/pdf text extraction
│   │   ├── step2_markdown_ir.py # markdown block translation
│   │   ├── step3_structure.py   # heading/title block heuristics
│   │   ├── step4_citation_ranges.py # [1-5] parsing logic 
│   │   ├── ...
│   │   └── step12_compile.py    # DOCX binary generator
│   └── styles/               # Academic Configurations (JSON & CSL)
│       └── apa.json, ieee.json, etc.
│
├── test_samples/             # Publicly available test manuscripts
└── README.md                 # You are here
```

<br/>

## 🛠️ Architecture

CiteSync operates on a decoupled, multi-tier architecture designed for speed and academic precision. 

### 12-Step Processing Pipeline
Unlike a generic LLM wrapper that hallucinates full documents, CiteSync uses a deterministic 12-step neuro-symbolic pipeline:
1. **Ingestion & Parsing** (extracts readable blocks from PDFs/DOCX with physical layout protection).
2. **Markdown IR Translation** (converts extracted blocks into a normalized intermediate representation).
3. **Structure Detection** (uses heuristics and LLMs to classify title, authors, abstract, and headings).
4. **Citation Extraction** (parses and matches numeric ranges like `[1-5]` or Author-Date patterns).
5. **Reference Extraction** (splits unstructured reference lists into distinct semantic entries).
6. **Metadata Resolution** (multi-threaded API lookups for DOIs and Authors, protected by strict text-matching to prevent hallucination).
7. **Rule Loading** (dynamically loads journal-specific formatting instructions).
8. **AI Engine Formatting** (LLM strictly applies casing and numbering styles to headings and captions).
9. **CSL Rendering** (transforms matched citations against the official journal CSL).
10. **Validation & Consistency** (cross-checks references with in-text citations to log orphans/missing items).
11. **Compliance Scoring** (calculates a sophisticated 0-100 score prioritizing citation accuracy).
12. **DOCX Export** (compiles the final binary with automated block deduplication).

<br/>

## 💻 Local Development Setup

To run this repository locally, you will need **Node.js** and **Python 3.12+**. 

### 1. Setup the Backend API
The core AI formatting engine runs on FastAPI.
```bash
# Navigate to the backend
cd backend

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # Or `.venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt
```

**Configure API Keys:** 
Copy the `.env.example` file to `.env` and add your Mistral API Key. (The free tier is sufficient).
```env
MISTRAL_API_KEY=your_key_here
```

**Start the Server:**
```bash
python -m uvicorn main:app --reload --port 8000
```


### 2. Setup the Frontend Client
The interactive compliance dashboard and file uploader run on Next.js.
```bash
# Navigate to the frontend
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The application will now be running at [http://localhost:3000](http://localhost:3000).

---

<div align="center">
<i>Built with precision for academic compliance.</i>
</div>
