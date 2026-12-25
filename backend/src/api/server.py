import os
import shutil
import tempfile
import uuid
import logging
from typing import List

import logfire
from dotenv import load_dotenv

# Load env BEFORE anything that reads it
load_dotenv(override=True)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-logger")


from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from pydantic import BaseModel

from backend.src.config.logfire_setup import setup_logfire
from backend.src.api.telemetry import setup_telemetry
setup_telemetry()

from backend.src.graph.workflow import app as compliance_graph
from backend.src.api.jobs import job_store
from backend.src.config.settings import settings

app = FastAPI(
    title="Brand Guardian AI API",
    description="API for auditing video/audio/image/pdf content against brand compliance rules.",
    version="1.0.0",
)

setup_logfire(app) 


# -------------------- Models --------------------
class AuditRequest(BaseModel):
    video_url: str


class ComplianceIssue(BaseModel):
    category: str
    severity: str
    description: str


class AuditResponse(BaseModel):
    session_id: str
    video_id: str
    status: str
    final_report: str
    compliance_results: List[ComplianceIssue] = []
    detections: List[dict] = []
    transcript_preview: str = ""
    ocr_preview: str = ""


class JobCreated(BaseModel):
    job_id: str
    status: str


class JobStatus(BaseModel):
    job_id: str
    status: str
    media_type: str | None = None
    filename: str | None = None
    created_at: float | None = None
    updated_at: float | None = None
    result: dict | None = None
    error: str | None = None


# -------------------- Helpers --------------------
def _run_workflow_job(job_id: str, payload: dict):
    try:
        job_store.update(job_id, status="processing")
        final_state = compliance_graph.invoke(payload)
        result = {
            "video_id": final_state.get("video_id", payload.get("video_id")),
            "status": final_state.get("final_status", "UNKNOWN"),
            "final_report": final_state.get("final_report", "No report generated."),
            "compliance_results": final_state.get("compliance_results", []),
            "errors": final_state.get("errors", []),
            "detections": final_state.get("detections", []),
            "frames": len(final_state.get("frames", []) or []),
            "transcript_preview": (final_state.get("transcript") or "")[:500],
            "ocr_preview": (
                (final_state.get("ocr_text") or [""])[0][:500]
                if final_state.get("ocr_text") else ""
            ),
        }
        job_store.update(job_id, status="done", result=result)
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}")
        job_store.update(job_id, status="failed", error=str(e))


# -------------------- Endpoints --------------------
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Brand Guardian AI"}


@app.post("/audit", response_model=AuditResponse)
async def audit_video(request: AuditRequest):
    """Synchronous audit for a YouTube URL."""
    session_id = str(uuid.uuid4())
    video_id_short = f"vid_{session_id[:8]}"
    logger.info(f"Received Audit Request: {request.video_url} (Session: {session_id})")

    initial_inputs = {
        "video_url": request.video_url,
        "video_id": video_id_short,
        "compliance_results": [],
        "errors": [],
    }
    try:
        final_state = compliance_graph.invoke(initial_inputs)
        return AuditResponse(
            session_id=session_id,
            video_id=final_state.get("video_id", video_id_short),
            status=final_state.get("final_status", "UNKNOWN"),
            final_report=final_state.get("final_report", "No Report generated."),
            compliance_results=final_state.get("compliance_results", []),
            detections=final_state.get("detections", []),
            transcript_preview=(final_state.get("transcript") or "")[:500],
            ocr_preview=(
                (final_state.get("ocr_text") or [""])[0][:500]
                if final_state.get("ocr_text") else ""
            ),
        )
    except Exception as e:
        logger.error(f"Audit Failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Workflow Execution Failed: {str(e)}")


@app.post("/audit/file", response_model=JobCreated)
async def audit_file(
    background: BackgroundTasks,
    file: UploadFile = File(...),
    media_type: str = Form(..., description="video | audio | image | pdf"),
):
    if media_type not in {"video", "audio", "image", "pdf"}:
        raise HTTPException(400, f"Unsupported media_type: {media_type}")

    session_id = str(uuid.uuid4())
    video_id_short = f"vid_{session_id[:8]}"

    _, ext = os.path.splitext(file.filename or "")
    tmp_dir = tempfile.mkdtemp(prefix="audit_")
    local_path = os.path.join(tmp_dir, f"{session_id}{ext}")

    with open(local_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    logger.info(f"Queued file job {session_id}: {file.filename} ({media_type})")

    job_store.create(session_id, {
        "media_type": media_type,
        "filename": file.filename,
        "video_id": video_id_short,
    })

    payload = {
        "local_file_path": local_path,
        "video_id": video_id_short,
        "media_type": media_type,
        "compliance_results": [],
        "errors": [],
    }

    background.add_task(_run_workflow_job, session_id, payload)
    return JobCreated(job_id=session_id, status="queued")


@app.get("/jobs/{job_id}", response_model=JobStatus)
def get_job(job_id: str):
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")
    return JobStatus(**job)


@app.get("/jobs", response_model=List[JobStatus])
def list_jobs():
    return [JobStatus(**j) for j in job_store.list_all()]