import operator
from typing import Annotated, Any, Dict, List, Optional, TypedDict


class ComplianceResult(TypedDict):
    category: str
    description: str
    severity: str
    timestamp: Optional[str]


class Detection(TypedDict):
    label: str
    confidence: float
    bbox: List[float]              # [x1, y1, x2, y2]
    timestamp: Optional[float]
    frame_path: Optional[str]


class VideoAuditState(TypedDict, total=False):
    # Input
    video_url: Optional[str]
    local_file_path: Optional[str]
    media_type: Optional[str]      # video | audio | image | pdf
    video_id: str

    # Ingestion / CV
    frames: List[Dict[str, Any]]
    detections: Annotated[List[Detection], operator.add]
    video_metadata: Optional[Dict[str, Any]]
    transcript: Optional[str]
    ocr_text: List[str]

    # Analysis
    compliance_results: Annotated[List[ComplianceResult], operator.add]

    # Output
    final_status: str
    final_report: str

    # Observability
    errors: Annotated[List[str], operator.add]