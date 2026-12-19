import os
import time
import requests
from backend.src.config.settings import settings

# API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

# settings.API_BASE_URL


def health():
    try:
        r = requests.get(f"{settings.API_BASE_URL}/health", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"status": "unreachable", "error": str(e)}


def audit_url(video_url: str) -> dict:
    r = requests.post(f"{settings.API_BASE_URL}/audit", json={"video_url": video_url}, timeout=1800)
    if r.status_code >= 400:
        raise Exception(f"{r.status_code}: {r.text}")
    return r.json()


def audit_file(local_path: str, filename: str, media_type: str) -> str:
    with open(local_path, "rb") as f:
        files = {"file": (filename, f)}
        data = {"media_type": media_type}
        r = requests.post(f"{settings.API_BASE_URL}/audit/file", files=files, data=data, timeout=120)
    if r.status_code >= 400:
        raise Exception(f"{r.status_code}: {r.text}")
    return r.json()["job_id"]


def get_job(job_id: str) -> dict:
    r = requests.get(f"{settings.API_BASE_URL}/jobs/{job_id}", timeout=15)
    if r.status_code >= 400:
        raise Exception(f"{r.status_code}: {r.text}")
    return r.json()


def list_jobs() -> list:
    r = requests.get(f"{settings.API_BASE_URL}/jobs", timeout=15)
    if r.status_code >= 400:
        return []
    return r.json()


def wait_for_job(job_id: str, poll: float = 3.0):
    """Generator yielding job status until done/failed."""
    while True:
        job = get_job(job_id)
        yield job
        if job.get("status") in {"done", "failed"}:
            break
        time.sleep(poll)