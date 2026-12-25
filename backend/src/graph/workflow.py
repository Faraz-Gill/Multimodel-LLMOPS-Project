from langgraph.graph import StateGraph, END
from backend.src.graph.state import VideoAuditState
from backend.src.graph.nodes import (
    route_media_node,
    index_video_node,
    ocr_node,
    audio_node,
    audit_content_node,
    frame_extractor_node,
    visual_detect_node,
)


def _route(state: VideoAuditState) -> str:
    return state.get("media_type", "unknown")


def _after_ocr(state: VideoAuditState) -> str:
    return "visual_detect" if state.get("media_type") == "image" else "auditor"


def create_graph():
    wf = StateGraph(VideoAuditState)

    wf.add_node("router", route_media_node)
    wf.add_node("indexer", index_video_node)
    wf.add_node("ocr", ocr_node)
    wf.add_node("audio", audio_node)
    wf.add_node("auditor", audit_content_node)
    wf.add_node("frame_extractor", frame_extractor_node)
    wf.add_node("visual_detect", visual_detect_node)

    wf.set_entry_point("router")

    wf.add_conditional_edges(
        "router", _route,
        {
            "youtube": "indexer",          # YouTube → yt-dlp + Whisper → frames + YOLO
            "video": "frame_extractor",    # uploaded video → frames + YOLO
            "image": "ocr",
            "pdf": "ocr",
            "audio": "audio",
            "unknown": END,
        },
    )

    # YouTube: indexer → frame_extractor → visual_detect → auditor
    wf.add_edge("indexer", "frame_extractor")

    # Uploaded video: frame_extractor → visual_detect → auditor
    wf.add_edge("frame_extractor", "visual_detect")
    wf.add_edge("visual_detect", "auditor")

    # Image: ocr → visual_detect → auditor
    wf.add_conditional_edges(
        "ocr", _after_ocr,
        {"visual_detect": "visual_detect", "auditor": "auditor"},
    )

    # Audio / PDF: → auditor
    wf.add_edge("audio", "auditor")

    wf.add_edge("auditor", END)
    return wf.compile()


app = create_graph()