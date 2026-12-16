<<<<<<< HEAD
import os
import shutil
import tempfile
import uuid
import logging
import logfire
from typing import List

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from pydantic import BaseModel

from dotenv import load_dotenv
load_dotenv(override=True)


from backend.src.config.logfire_setup import setup_logfire

# Configure Logfire once, at process start
logfire.configure(
    service_name="brand-guardian-local",
    send_to_logfire=bool(os.getenv("LOGFIRE_TOKEN")),  # cloud if token present, else local-only
    inspect_arguments=False,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-logger")

from backend.src.api.telemetry import setup_telemetry
setup_telemetry()

from backend.src.graph.workflow import app as compliance_graph
from backend.src.api.jobs import job_store
from backend.src.config.settings import settings

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger("api-logger")

app = FastAPI(
    title="Brand Guardian AI API",
    description="API for auditing video/audio/image/pdf content against brand compliance rules.",
    version="1.0.0",
)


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
            "transcript_preview": (final_state.get("transcript") or "")[:500],
            "ocr_preview": (final_state.get("ocr_text") or [""])[0][:500] if final_state.get("ocr_text") else "",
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
    """Synchronous audit for a YouTube URL (keeps existing behavior)."""
    session_id = str(uuid.uuid4())
    video_id_short = f"vid_{session_id[:8]}"
    logger.info(f"Received Audit Request: {request.video_url} (Session: {session_id})")

    initial_inputs = {
        "video_url": request.video_url,
        "video_id": video_id_short,
        "media_type": "video",
        "compliance_results": [],
        "errors": [],
    }
    try:
        final_state = compliance_graph.invoke(initial_inputs)
        return AuditResponse(
            session_id=session_id,
            video_id=final_state.get("video_id", video_id_short),
=======
import uuid # Generate unique session IDs
import logging # Application logging
from fastapi import FastAPI, HTTPException
# FastAPI = modern web framework (like Flask but faster)
# HTTPException = handles errors with proper HTTP status codes

from pydantic import BaseModel
# Pydantic = data validation library (ensures API requests have correct format)

from typing import List, Optional
# Type hints for better code clarity and auto-completion

# ============= STEP 1: LOAD ENVIRONMENT VARIABLES ===============
# CRITICAL: Must happen BEFORE importing modules that need env vars
from dotenv import load_dotenv
load_dotenv(override=True)
# Reads .env file and sets environment variables
# Example .env contents:
#   AZURE_SEARCH_KEY=abc123
#   APPLICATIONINSIGHTS_CONNECTION_STRING=...

# ============== STEP 2: INITIALIZE TELEMETRY ===============
from backend.src.api.telemetry import setup_telemetry
setup_telemetry()
# ☝️ "Activates the sensors" - starts tracking all API activity
# Must happen AFTER load_dotenv() but BEFORE creating FASTAPI app

# =============== STEP 3: IMPORT WORKFLOW GRAPH ==============
from backend.src.graph.workflow import app as compliance_graph
# Imports your LangGraph workflow (Indexer = Auditor)
# Renamed to "compliance_graph" to avoid confusion with FASTAPI's "app"

# =============== STEP 4: CONFIGURE LOGGING ===============
logging.basicConfig(level=logging.INFO)
# Sets default log level (INFO = important events, not debug spam)

logger = logging.getLogger("api-logger")
# Creates named logger for this module

# =============== STEP 5: CREATE FASTAPI APPLICATION ===============
app = FastAPI(
    # Metadata for auto_generated API document (Swagger UI)
    title="Brand Guardian AI API",
    description="API FOR auditing video content against brand comliance rules.",
    version="1.0.0"
)
 
# FastAPI automatically creates:
# - Interactive docs at http://localhost:8000/docs
# - OpenAPI schema at http://localhost:8000/openapi.json

# ================ STEP 6: DEFINE DATA MODELS (PYDANTIC) =============
# --- REQUEST MODEL ---
class AuditRequest(BaseModel):
    """
    Define the expected structure of incoming API requests.

    Pydantic validates that:
    - The request contains a "video_url" field
    - The value is a string (not int, list, etc.)

    Example valid request:
    {
        "video_url": "https://youtu.be/abc123
    }

    Example invalid request (raises 422 error):
    {
    "video_url": 12345 ← Not a string!
    }
    """
    video_url: str # Required string field

# --- NESTED MODEL ---
class ComplianceIssue(BaseModel):
    """
    Defines the structure of a single compliance violation.

    Used inside AuditResponse to represent each violation found.
    """
    category: str       # Example: "Misleading Claims"
    severity: str       # Example: "CRITICAL"
    description: str   # Example: "Absolute guarantee detected at 00:32"

# --- RESPONSE MODEL ---
class AuditResponse(BaseModel):
    """
    Defines the structure of API responses.

    FastAPI uses this to:
    1. Validate the response before sending (catches bugs)
    2. Auto-generate API documentation (shows users what to expect)
    3. Provide type hints for fronted developers

    Example response:
    {
        "session_id": "ce6c43bb-c71a-4f16-a377-8b493502fee2",
        "video_id": "vid_ce6c43bb",
        "status": "FAIL",
        "final_report": "Video contains 2 critical violations...",
        "compliance_results": [
            {
                "category": "Misleading Claims",
                "severity": "CRITICAL",
                "description": "Absolute gurantee at 00:32"
            }
        ]
    }
    """
    session_id: str                             # Unique audit session ID
    video_id: str                               # Shortened video identifier
    status: str                                 # Pass or Fail
    final_report: str                           # AI-generated summary
    compliance_results: List[ComplianceIssue]   # List of violations (can be empty)

# ============== STEP 7: DEFINE MAIN ENDPOINT =============
@app.post("/audit", response_model=AuditResponse)
# ↑ @app.post = Decorator that registers this function as a POST endpoint
# ↑ "/audit" = URL path (http://localhost:8000/audit)
# ↑ response_model = Tells FastAPI to validate response matches AuditResponse

async def audit_video(request: AuditRequest):
    """
    Main API endpoint that triggers the compliance audit workflow.

    HTTPS Method: POST 
    URL: http://localhost: 8000/audit

    Request Body:
    {
        "video_url": "https://youtu.be/abc123"
    }

    Response: AuditResponse object (defined above)

    Process:
    1. Generate unique session ID
    2. Prepare input for LangGraph workflow
    3. Invoke the graph (Indexer → Auditor)
    4. Return formatted results
    """

    # ============ Generate SESSION ID ============
    session_id = str(uuid.uuid4())
    # Create unique ID like: "ce6c43bb-c71a-4f16-a377-8b493502fee2"

    video_id_short = f"vid_{session_id[:8]}"
    # Takes first 8 characters: "vid_ce6c43bb"
    # Easier to reference in logs/UI than full UUID

    # ============ LOG INCOMING REQUEST ============
    logger.info("Received Audit Request: {request.video_url} (Session: {session_id})")
    # Example output: "received Audit Request: https://youtu.be/abc Session: ce6c43bb...)"

    # ============ PREPARE GRAPH INPUT =============
    initial_inputs = {
        "video_url": request.video_url, # From the API request
        "video_id": video_id_short,     # Generated ID
        "compliance_results": [],       # Will be populated by Auditor
        "errors": []                    # Tracks any processing errors
    }

    try:
        # ============= INVOKE LANGGRAPH WORKFLOW =============
        # this is the SAME logic from main.py - just wrapped in an API
        final_state = compliance_graph.invoke(initial_inputs)
        # ↑ Blocking call - waits for entire workflow to complete
        # ↑ FLOW: START → Indexer → END
        # ↑ Returns: Final state dictionary with all resutls

        # NOTE: In production, you'd use:
        # await compliance_graph.ainvoke(initial_inputs)
        # ↑ Async version - doesn't block the server while processing
        # ============= MAP GRAPH OUTPUT TO API RESPONSE =============

        # ============= MAP GRAPH OUTPUT TO API RESPONSE =============
        return AuditResponse(
            session_id=session_id,
            video_id=final_state.get("video_id"),
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
            status=final_state.get("final_status", "UNKNOWN"),
            final_report=final_state.get("final_report", "No Report generated."),
            compliance_results=final_state.get("compliance_results", []),
        )
<<<<<<< HEAD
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
=======
        # FastAPI automatically converts this Pydantic object to JSON
    except Exception as e:
        # ============ ERROR HANDLING ============
        logger.error(f"Audit Failed: {str(e)}")
        # log the error for debugging

        raise HTTPException(
            status_code=500, # 500 Interneal Server Error
            detail=f"Workflow Execution Failed: {str(e)}"
            # Returns this error message to the client
        )
        # Example error response:
        # {
        #   "detail": "Workflow Execution Failed: YouTube download error"
        #}

@app.get("/health")
# ↑ GET request at http://localhost:8000/health
def health_check():
    """
    Simple endpoint to verify the API is running.

    Used by:
    - Load balancers (to check if server is alive)
    - Monitoring systems (uptime checks)
    - Developers (quick test that server started)

    Example usage:
    curl http://localhost:8000/health

    Response:
    {
        "status": "healthy",
        "service": Brand Guardian AI"
    }
    """
    return {"status": "healthy", "service": "Brand Guardian AI"}
    # FastAPI automatically converts dict to JSON response

# =========== STEP 9: RUN INSTRUCTIONS (IN COMMENTS) ============
"""
To execute
uv run uvicorn backend.src.api.server:app --reload

Command breakdown:
- uv run        = Run with UV package manager
- uvicorn       = ASGI server (like Gunicorn but async)
- backend.src.api.server:app = Python path to FastAPI app object
--reload        = Auto-restart server when code changes (dev mode)

Server starts at: http://localhost:8000

Access points:
- API Docs: http://localhost:8000/docs (intereactive Swagger UI)
- Health:   http://localhost:8000/health
- Main API: POST http://localhost:8000/audit
"""

"""
## How the API Works (Request Flow)
"""

"""
1. Client sends POST request:
    POST http://localhost:8000/audit
    Body: {"video_url": ""https://youtu.be/abc123"}

2. FastAPI receives request:
    - Validates request matches AuditRequest model
    - Calls audit_video() function

3. audit_video() executes:
    - Generates session ID
    - Prepares initial_inputs dict
    - Calls compliance_graph.invoke()
    
4. LangGraph workflow runs:
    START → Indexer → Auditor → END

5. Function returns AuditResponse:
    - FastAPI validates response matches model
    - Converts Pydantic object to JSON
    - Sends HTTP response to client

6. Azure Monitor captures:
    - Request duration
    - HTTP satus code
    - Any errors
    - Graph execution trace
    """
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
