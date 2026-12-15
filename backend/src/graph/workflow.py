import os
from langgraph.graph import StateGraph, END

from backend.src.graph.state import VideoAuditState
from backend.src.graph.nodes import (
    route_media_node,
    index_video_node,
    ocr_node,
    audio_node,
    audit_content_node,
)

USE_LOCAL_MOCK = os.getenv("USE_LOCAL_MOCK", "false").lower() == "true"


def _route(state: VideoAuditState) -> str:
    """Conditional edge: route based on media_type (and mock mode)."""
    mt = state.get("media_type", "unknown")

    # In local mock mode, any non-YouTube video goes straight to Whisper
    # (avoids instantiating Azure Video Indexer entirely).
    if USE_LOCAL_MOCK and mt == "video" and not state.get("video_url"):
        return "audio"

    return mt


def create_graph():
    wf = StateGraph(VideoAuditState)

    wf.add_node("router", route_media_node)
    wf.add_node("indexer", index_video_node)
    wf.add_node("ocr", ocr_node)
    wf.add_node("audio", audio_node)
    wf.add_node("auditor", audit_content_node)

    wf.set_entry_point("router")

    wf.add_conditional_edges(
        "router",
        _route,
        {
            "video": "indexer",   # YouTube URL → indexer (local branch inside node)
            "image": "ocr",
            "pdf": "ocr",
            "audio": "audio",
            "unknown": END,
        },
    )

    wf.add_edge("indexer", "auditor")
    wf.add_edge("ocr", "auditor")
    wf.add_edge("audio", "auditor")
    wf.add_edge("auditor", END)

    return wf.compile()


app = create_graph()