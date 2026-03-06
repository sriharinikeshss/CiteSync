"""
CiteSync Backend — FastAPI Entry Point (simplified).
Only /format is needed — DOCX is returned as base64 in the JSON response.
"""
import io
import os
import uuid
import time
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from pipeline import _run_pipeline_internal
from models import PipelineResult

app = FastAPI(title="CiteSync API", version="1.0.0")

# Persistent cache for formatted files (Moved to project root to avoid Uvicorn reload loops)
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(os.path.dirname(BACKEND_DIR), "tmp_downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "Content-Length"],
)

ALLOWED_EXTENSIONS = {"docx", "pdf", "txt", "md"}


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "CiteSync"}


@app.post("/format", response_model=PipelineResult)
def format_manuscript(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    style: str = Form("APA"),
    custom_guidelines: str = Form(""),
):
    """
    Run the 12-step pipeline. Returns JSON with compliance report
    and a result_id for downloading the binary DOCX.
    """
    # Trigger non-blocking cleanup of stale files
    background_tasks.add_task(_cleanup_old_files)

    ext = (file.filename or "").lower().split(".")[-1]
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '.{ext}'. Use DOCX, PDF, or TXT.")

    file_bytes = file.file.read()
    filename = file.filename or "manuscript.docx"

    # Run pipeline
    result = _run_pipeline_internal(
        file_bytes=file_bytes,
        filename=filename,
        style=style,
        custom_guidelines=custom_guidelines,
    )


    if not result.success:
        msg = result.compliance.structural_issues[0] if result.compliance.structural_issues else "Pipeline error"
        raise HTTPException(status_code=500, detail=msg)

    # Store formatted bytes as a temporary file
    res_id = str(uuid.uuid4())
    base_name = os.path.splitext(filename)[0]
    safe_docx = f"formatted_{base_name}.docx"
    safe_md = f"formatted_{base_name}.md"
    
    docx_path = os.path.join(DOWNLOAD_DIR, f"{res_id}.docx")
    md_path = os.path.join(DOWNLOAD_DIR, f"{res_id}.md")
    
    # Save DOCX
    with open(docx_path, "wb") as f:
        f.write(result.docx_bytes)
    
    # Save MD
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(result.formatted_text)
    
    # Store metadata mapping
    with open(f"{docx_path}.meta", "w") as f:
        f.write(safe_docx)
    
    with open(f"{md_path}.meta", "w") as f:
        f.write(safe_md)

    print(f"[API] Result generated: {res_id} ({len(result.docx_bytes)} bytes)")

    return PipelineResult(
        success=True,
        ai_active=result.ai_active,
        result_id=res_id,
        original_text=result.original_text,
        formatted_text=result.formatted_text,
        compliance=result.compliance
    )


@app.get("/download/{result_id}")
def download_file(result_id: str):
    """Serve the binary DOCX file from the file cache."""
    file_path = os.path.join(DOWNLOAD_DIR, f"{result_id}.docx")
    meta_path = f"{file_path}.meta"
    
    if not os.path.exists(file_path):
        print(f"[API] 404: File {result_id} not found in {DOWNLOAD_DIR}")
        raise HTTPException(status_code=404, detail="File expired or not found. Please re-upload.")
    
    # Get original formatted filename
    filename = "formatted_manuscript.docx"
    if os.path.exists(meta_path):
        with open(meta_path, "r") as f:
            filename = f.read().strip()
    
    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )


@app.get("/download-md/{result_id}")
def download_md_file(result_id: str):
    """Serve the formatted Markdown file from the file cache."""
    file_path = os.path.join(DOWNLOAD_DIR, f"{result_id}.md")
    meta_path = f"{file_path}.meta"
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Markdown file not found.")
    
    filename = "formatted_manuscript.md"
    if os.path.exists(meta_path):
        with open(meta_path, "r") as f:
            filename = f.read().strip()
    
    return FileResponse(
        path=file_path,
        media_type="text/markdown",
        filename=filename
    )


def _cleanup_old_files():
    """Background task to delete files older than 24 hours."""
    now = time.time()
    day_in_seconds = 24 * 3600
    try:
        for f in os.listdir(DOWNLOAD_DIR):
            fpath = os.path.join(DOWNLOAD_DIR, f)
            if os.path.isfile(fpath):
                if now - os.path.getmtime(fpath) > day_in_seconds:
                    os.remove(fpath)
                    print(f"[Cleanup] Deleted stale file: {f}")
    except Exception as e:
        print(f"[Cleanup] Error: {e}")

