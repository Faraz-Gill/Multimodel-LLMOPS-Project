import json
import os
import logging
import re
import uuid
from typing import Any, Dict

import logfire
from dotenv import load_dotenv
load_dotenv(override=True)

from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_community.vectorstores import AzureSearch
from langchain_core.messages import SystemMessage, HumanMessage

from backend.src.graph.state import VideoAuditState
from backend.src.services import VideoIndexerService, OCRService, AudioService
from backend.src.config.settings import settings

import tempfile
from backend.src.config.settings import settings
from backend.src.services import (
    VideoIndexerService, OCRService, AudioService,
    VideoFrameService, DetectionService,
)
from backend.src.config.logfire_setup import setup_logfire
setup_logfire()

logger = logging.getLogger("brand-guardian")
logging.basicConfig(level=logging.INFO)

USE_LOCAL_MOCK = settings.use_local_mock


# -----------------------------------------------------------
# ROUTER
# -----------------------------------------------------------
def route_media_node(state: VideoAuditState) -> Dict[str, Any]:
    with logfire.span(
        "router",
        media_type=state.get("media_type"),
        has_url=bool(state.get("video_url")),
        local_file=state.get("local_file_path"),
    ):
        mt = state.get("media_type")
        if mt:
            logfire.info(f"Router: explicit media_type={mt}")
            return {"media_type": mt}

        if state.get("video_url"):
            logfire.info("Router: detected YouTube URL → video")
            return {"media_type": "video"}

        path = state.get("local_file_path", "")
        ext = os.path.splitext(path)[1].lower()
        if ext in {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}:
            logfire.info(f"Router: {ext} → image")
            return {"media_type": "image"}
        if ext == ".pdf":
            logfire.info(f"Router: {ext} → pdf")
            return {"media_type": "pdf"}
        if ext in {".mp3", ".wav", ".m4a", ".flac", ".ogg"}:
            logfire.info(f"Router: {ext} → audio")
            return {"media_type": "audio"}
        if ext in {".mp4", ".mov", ".mkv", ".webm"}:
            logfire.info(f"Router: {ext} → video")
            return {"media_type": "video"}

        logfire.error(f"Router: unsupported media: {path}")
        return {"media_type": "unknown", "errors": [f"Unsupported media: {path}"]}


# -----------------------------------------------------------
# INDEXER (video) — Azure VI in cloud, Whisper in local
# -----------------------------------------------------------
def index_video_node(state: VideoAuditState) -> Dict[str, Any]:
    video_url = state.get("video_url")
    video_id = state.get("video_id") or f"vid_{uuid.uuid4().hex[:8]}"
    local_file = state.get("local_file_path")

    with logfire.span(
        "indexer_node",
        local_mock=USE_LOCAL_MOCK,
        video_url=video_url,
        local_file=local_file,
    ):
        logger.info(f"[Indexer] local_mock={USE_LOCAL_MOCK} url={video_url} file={local_file}")
        dl_name = f"temp_audit_{video_id}.mp4"

        try:
            if USE_LOCAL_MOCK:
                if video_url:
                    if "youtube.com" not in video_url and "youtu.be" not in video_url:
                        raise Exception("Only YouTube URLs supported.")
                    import yt_dlp

                    cookie_paths = [
                        "/app/backend/data/cookies.txt",  # Docker
                        "backend/data/cookies.txt",       # Host
                    ]
                    cookiefile = next((p for p in cookie_paths if os.path.exists(p)), None)

                    yt_opts = {
                        "format": "best",
                        "outtmpl": dl_name,
                        "quiet": True,
                        "extractor_args": {
                            "youtube": {"player_client": ["ios", "tv", "mweb"]}
                        },
                    }
                    if cookiefile:
                        yt_opts["cookiefile"] = cookiefile

                    with yt_dlp.YoutubeDL(yt_opts) as ydl:
                        ydl.download([video_url])
                    local_path = dl_name
                elif local_file:
                    local_path = local_file
                else:
                    raise Exception("No video_url or local_file_path.")

                svc = AudioService(model_size="base")
                wav = svc.extract_audio_from_video(local_path)
                try:
                    transcript = svc.transcribe_audio(wav)
                finally:
                    if os.path.exists(wav):
                        os.remove(wav)

                if video_url and os.path.exists(dl_name):
                    os.remove(dl_name)

                logfire.info(
                    "Indexer (local mock) complete",
                    transcript_chars=len(transcript),
                )
                return {
                    "transcript": transcript,
                    "ocr_text": [],
                    "video_metadata": {"platform": "local_whisper", "source": video_id},
                }

            # ---- CLOUD PATH (Azure VI) ----
            vi = VideoIndexerService()
            if video_url:
                if "youtube.com" not in video_url and "youtu.be" not in video_url:
                    raise Exception("Only YouTube URLs supported for remote video.")
                local_path = vi.download_youtube_video(video_url, output_path=dl_name)
            elif local_file:
                local_path = local_file
            else:
                raise Exception("No video_url or local_file_path.")

            azure_id = vi.upload_video(local_path, video_name=video_id)
            if video_url and os.path.exists(local_path):
                os.remove(local_path)

            raw = vi.wait_for_processing(azure_id)
            data = vi.extract_data(raw)
            logfire.info(
                "Indexer (Azure VI) complete",
                azure_id=azure_id,
                transcript_chars=len(data.get("transcript", "")),
            )
            return data

        except Exception as e:
            logfire.error(f"Indexer failed: {e}")
            return {
                "errors": [str(e)],
                "final_status": "FAIL",
                "transcript": "",
                "ocr_text": [],
            }


# -----------------------------------------------------------
# OCR
# -----------------------------------------------------------
def ocr_node(state: VideoAuditState) -> Dict[str, Any]:
    path = state.get("local_file_path")
    mt = state.get("media_type")

    with logfire.span("ocr_node", media_type=mt, path=path):
        try:
            svc = OCRService()
            text = (
                svc.extract_text_from_image(path)
                if mt == "image"
                else svc.extract_text_from_pdf(path)
            )
            logfire.info(
                f"OCR extracted {len(text)} chars",
                chars=len(text),
                preview=text[:120],
            )
            return {
                "ocr_text": [text] if text else [],
                "transcript": "",
                "video_metadata": {
                    "platform": mt,
                    "source": os.path.basename(path or ""),
                },
            }
        except Exception as e:
            logfire.error(f"OCR failed: {e}")
            return {
                "errors": [str(e)],
                "final_status": "FAIL",
                "ocr_text": [],
                "transcript": "",
            }


# -----------------------------------------------------------
# AUDIO
# -----------------------------------------------------------
def audio_node(state: VideoAuditState) -> Dict[str, Any]:
    path = state.get("local_file_path")
    mt = state.get("media_type")

    with logfire.span("audio_node", media_type=mt, path=path):
        try:
            svc = AudioService(model_size="base")
            if mt == "video":
                wav = svc.extract_audio_from_video(path)
                try:
                    transcript = svc.transcribe_audio(wav)
                finally:
                    if os.path.exists(wav):
                        os.remove(wav)
            else:
                transcript = svc.transcribe_audio(path)

            logfire.info(
                f"Whisper transcribed {len(transcript)} chars",
                chars=len(transcript),
                preview=transcript[:120],
            )
            return {
                "transcript": transcript,
                "ocr_text": [],
                "video_metadata": {
                    "platform": mt,
                    "source": os.path.basename(path or ""),
                },
            }
        except Exception as e:
            logfire.error(f"Audio failed: {e}")
            return {
                "errors": [str(e)],
                "final_status": "FAIL",
                "transcript": "",
                "ocr_text": [],
            }


# -----------------------------------------------------------
# LOCAL AUDITOR — ChromaDB + Groq
# -----------------------------------------------------------
_LOCAL_VECTOR_STORE = None
_LOCAL_LLM = None


def _get_local_store():
    """Lazy-load ChromaDB index built by build_local_index.py."""
    global _LOCAL_VECTOR_STORE
    if _LOCAL_VECTOR_STORE is None:
        from langchain_huggingface import HuggingFaceEmbeddings
        from langchain_chroma import Chroma

        index_dir = settings.local_index_dir
        if not os.path.exists(index_dir):
            raise Exception(
                f"Local index not found at '{index_dir}'. "
                f"Run: uv run python backend/scripts/build_local_index.py"
            )

        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        _LOCAL_VECTOR_STORE = Chroma(
            persist_directory=index_dir,
            embedding_function=embeddings,
        )
    return _LOCAL_VECTOR_STORE


def _get_local_llm():
    """Groq-hosted LLM (replaces Ollama)."""
    global _LOCAL_LLM
    if _LOCAL_LLM is None:
        from langchain_groq import ChatGroq

        api_key = settings.groq_api_key
        if not api_key:
            raise Exception("GROQ_API_KEY not set in .env")
        model = settings.groq_model
        _LOCAL_LLM = ChatGroq(
            model=model,
            temperature=0,
            api_key=api_key,
        )
    return _LOCAL_LLM


def _local_audit(transcript: str, ocr_text: list, detections: list | None = None) -> Dict[str, Any]:
    detections = detections or []
    combined = f"{transcript} {' '.join(ocr_text)}".strip()

    if not combined and not detections:
        return {
            "final_status": "FAIL",
            "final_report": "No content to audit.",
            "compliance_results": [],
        }

    # Retrieval (use text; if no text but detections exist, search by detected labels)
    query = combined or " ".join(d.get("label", "") for d in detections)
    ...
    # In user_message, append:
    import json as _j
    det_summary = _j.dumps(
        [{"label": d["label"], "confidence": d["confidence"], "timestamp": d.get("timestamp")} for d in detections[:20]],
        indent=1,
    )

    try:
        store = _get_local_store()
        docs = store.similarity_search(combined, k=3)
    except Exception as e:
        logger.error(f"[LocalAudit] Retrieval failed: {e}")
        return {
            "final_status": "FAIL",
            "final_report": f"Retrieval failed: {e}",
            "compliance_results": [],
            "errors": [str(e)],
        }

    rules = "\n\n".join(d.page_content for d in docs) if docs else "(no rules retrieved)"
    sources = list({d.metadata.get("source", "?") for d in docs})
    logger.info(f"[LocalAudit] Retrieved {len(docs)} chunks from {sources}")

    system_prompt = f"""
You are a senior Brand Compliance Auditor.

OFFICIAL REGULATORY RULES (from local PDFs):
{rules}

INSTRUCTIONS:
1. Analyze the transcript and OCR text below.
2. Identify violations of the regulatory rules above.
3. Return STRICT JSON ONLY (no markdown fences), in this exact format:

{{
  "compliance_results": [
    {{
      "category": "Claim Validation",
      "severity": "CRITICAL",
      "description": "Explanation of the violation referencing the rule..."
    }}
  ],
  "status": "PASS",
  "final_report": "Summary of findings..."
}}

Rules:
- severity must be "CRITICAL" or "WARNING"
- If no violations found: "status":"PASS", "compliance_results": []
- If violations found: "status":"FAIL"
"""

    user_message = f"""
VIDEO METADATA: ...
TRANSCRIPT: {transcript}
ON-SCREEN TEXT (OCR): {ocr_text}
VISUAL DETECTIONS (YOLO): {det_summary}
"""

    try:
        llm = _get_local_llm()
        response = llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ]
        )
        content = response.content

        if "```" in content:
            m = re.search(r"```(?:json)?(.*?)```", content, re.DOTALL)
            if m:
                content = m.group(1)

        data = json.loads(content.strip())
        logger.info(
            f"[LocalAudit] Groq result: status={data.get('status')}, "
            f"issues={len(data.get('compliance_results', []))}"
        )

        return {
            "compliance_results": data.get("compliance_results", []),
            "final_status": data.get("status", "FAIL"),
            "final_report": data.get("final_report", "No report generated."),
        }
    except Exception as e:
        logger.error(f"[LocalAudit] Groq LLM failed: {e}")
        return {
            "errors": [str(e)],
            "final_status": "FAIL",
            "final_report": f"Groq LLM audit failed: {e}",
            "compliance_results": [],
        }

# --------------CV NODES-----------------
def frame_extractor_node(state: VideoAuditState) -> Dict[str, Any]:
    """Extract sampled frames from a local video file."""
    path = state.get("local_file_path")
    with logfire.span("node.frame_extractor", path=path):
        try:
            out_dir = tempfile.mkdtemp(prefix="frames_")
            svc = VideoFrameService(
                sample_seconds=settings.frame_sample_seconds,
                max_frames=settings.max_frames,
            )
            frames = svc.extract_frames(path, out_dir)
            if not frames:
                raise Exception("No frames extracted from video.")
            return {"frames": frames}
        except Exception as e:
            logfire.error(f"Frame extraction failed: {e}")
            return {"errors": [str(e)], "frames": []}


def visual_detect_node(state: VideoAuditState) -> Dict[str, Any]:
    """Run YOLO detection on frames (video) or the uploaded image."""
    frames = state.get("frames") or []
    image_path = state.get("local_file_path") if state.get("media_type") == "image" else None

    with logfire.span("node.visual_detect", num_frames=len(frames), image=image_path):
        try:
            svc = DetectionService(
                model_path=settings.yolo_model_path,
                confidence=settings.detection_confidence,
            )
            all_dets = []
            if frames:
                for f in frames:
                    all_dets.extend(svc.detect(f["path"], timestamp=f.get("timestamp")))
            elif image_path:
                all_dets.extend(svc.detect(image_path, timestamp=None))
            else:
                logger.info("[VisualDetect] No frames or image — skipping")
            logfire.info("Visual detection complete", total_detections=len(all_dets))
            return {"detections": all_dets}
        except Exception as e:
            logfire.error(f"Visual detection failed: {e}")
            return {"errors": [str(e)], "detections": []}

def youtube_download_node(state: VideoAuditState) -> Dict[str, Any]:
    """Download a YouTube video locally so frame_extractor can process it."""
    video_url = state.get("video_url")
    video_id = state.get("video_id") or f"vid_{uuid.uuid4().hex[:8]}"

    with logfire.span("node.youtube_download", video_url=video_url):
        if not video_url:
            return {"errors": ["No video_url provided to youtube_download_node"]}

        if "youtube.com" not in video_url and "youtu.be" not in video_url:
            return {"errors": [f"Not a YouTube URL: {video_url}"]}

        try:
            import yt_dlp
            import tempfile

            out_dir = tempfile.mkdtemp(prefix="yt_")
            out_path = os.path.join(out_dir, f"{video_id}.mp4")

            # cookies optional (host or docker)
            cookiefile = None
            for p in ("backend/data/cookies.txt", "/app/backend/data/cookies.txt"):
                if os.path.exists(p):
                    cookiefile = p
                    break

            yt_opts = {
                "format": "best[ext=mp4]/best",
                "outtmpl": out_path,
                "quiet": True,
                "no_warnings": False,
                "extractor_args": {
                    "youtube": {"player_client": ["ios", "tv", "mweb"]}
                },
            }
            if cookiefile:
                yt_opts["cookiefile"] = cookiefile

            with yt_dlp.YoutubeDL(yt_opts) as ydl:
                ydl.download([video_url])

            logger.info(f"[YouTubeDownload] Saved to {out_path}")
            logfire.info("YouTube download complete", path=out_path)
            return {"local_file_path": out_path}
        except Exception as e:
            logfire.error(f"YouTube download failed: {e}")
            return {"errors": [str(e)]}

# -----------------------------------------------------------
# AUDITOR — routes to local mock or Azure RAG
# -----------------------------------------------------------
def audit_content_node(state: VideoAuditState) -> Dict[str, Any]:
    with logfire.span("auditor_node", local_mock=USE_LOCAL_MOCK):
        logger.info(f"[Auditor] local_mock={USE_LOCAL_MOCK}")
        transcript = state.get("transcript") or ""
        ocr_text = state.get("ocr_text") or []
        detections = state.get("detections") or []

        if not transcript and not ocr_text and not detections:
            return {"final_status": "FAIL", "final_report": "No content to audit."}

        # ---- LOCAL MOCK (Chroma + Groq) ----
        if USE_LOCAL_MOCK:
            return _local_audit(transcript, ocr_text, detections)
            logfire.info(
                "Auditor (local mock) complete",
                status=result["final_status"],
                violations=len(result["compliance_results"]),
            )
            return result

        # ---- CLOUD (Azure OpenAI + Azure Search) ----
        llm = AzureChatOpenAI(
            azure_deployment=os.environ.get("AZURE_OPENAI_DEPLOYMENT"),
            openai_api_version=os.environ.get("AZURE_OPENAI_API_VERSION"),
            temperature=0.0,
        )

        embeddings = AzureOpenAIEmbeddings(
            azure_deployment=os.getenv(
                "AZURE_OPENAI_EMBEDDING_DEPLOYEMENT", "text-embedding-3-small"
            ),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
        )

        vector_store = AzureSearch(
            azure_search_endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
            azure_search_key=os.getenv("AZURE_SEARCH_API_KEY"),
            index_name=os.getenv("AZURE_SEARCH_INDEX_NAME"),
            embedding_function=embeddings.embed_query,
        )

        query_text = f"{transcript} {' '.join(ocr_text)}".strip()
        docs = vector_store.similarity_search(query_text, k=3)
        rules = "\n\n".join(d.page_content for d in docs)

        system_prompt = f"""
        You are a senior Brand Compliance Auditor.
        OFFICIAL REGULATORY RULES:
        {rules}
        Return STRICT JSON only:
        {{"compliance_results":[{{"category":"...","severity":"CRITICAL|WARNING","description":"..."}}],
        "status":"PASS|FAIL","final_report":"..."}}
        """

        user_message = f"""
        METADATA: {state.get("video_metadata", {})}
        TRANSCRIPT: {transcript}
        OCR: {ocr_text}
        """

        response = None
        try:
            with logfire.span("azure_llm_invoke"):
                response = llm.invoke(
                    [
                        SystemMessage(content=system_prompt),
                        HumanMessage(content=user_message),
                    ]
                )
                content = response.content
                if "```" in content:
                    m = re.search(r"```(?:json)?(.*?)```", content, re.DOTALL)
                    if m:
                        content = m.group(1)
                data = json.loads(content.strip())
            return {
                "compliance_results": data.get("compliance_results", []),
                "final_status": data.get("status", "FAIL"),
                "final_report": data.get("final_report", "No report."),
            }
        except Exception as e:
            logger.error(f"Auditor failed: {e}")
            if response is not None:
                logger.error(f"Raw LLM: {response.content}")
            return {"errors": [str(e)], "final_status": "FAIL"}