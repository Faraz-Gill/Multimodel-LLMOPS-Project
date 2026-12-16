import json
import os
import time
import threading
from typing import Any, Dict, Optional
from backend.src.config.settings import settings


class JobStore:
    def __init__(self, path: Optional[str] = None):
        self.path = path or settings.jobs_file
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        self._lock = threading.Lock()
        self._data: Dict[str, Dict[str, Any]] = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _persist(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, default=str)

    def create(self, job_id: str, meta: Dict[str, Any]):
        with self._lock:
            self._data[job_id] = {
                "job_id": job_id,
                "status": "queued",
                "created_at": time.time(),
                "updated_at": time.time(),
                **meta,
            }
            self._persist()

    def update(self, job_id: str, **kw):
        with self._lock:
            if job_id in self._data:
                self._data[job_id].update(kw)
                self._data[job_id]["updated_at"] = time.time()
                self._persist()

    def get(self, job_id: str) -> Optional[Dict[str, Any]]:
        return self._data.get(job_id)

    def list_all(self) -> list:
        return sorted(self._data.values(), key=lambda j: j.get("created_at", 0), reverse=True)


job_store = JobStore()