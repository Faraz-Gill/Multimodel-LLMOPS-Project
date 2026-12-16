import json
import os
import logging
import re
import uuid
from typing import Any, Dict
<<<<<<< HEAD
import logfire

from dotenv import load_dotenv
load_dotenv(override=True) 
=======
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33

from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_community.vectorstores import AzureSearch
from langchain_core.messages import SystemMessage, HumanMessage

from backend.src.graph.state import VideoAuditState
from backend.src.services import VideoIndexerService, OCRService, AudioService

logger = logging.getLogger("brand-guardian")
logging.basicConfig(level=logging.INFO)

USE_LOCAL_MOCK = os.getenv("USE_LOCAL_MOCK", "false").lower() == "true"


# -----------------------------------------------------------
# ROUTER
# -----------------------------------------------------------
def route_media_node(state: VideoAuditState) -> Dict[str, Any]:
<<<<<<< HEAD
    with logfire.span("router", media_type=state.get("media_type"), has_url=bool(state.get("video_url")), local_file=state.get("local_file_path")):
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
=======
    mt = state.get("media_type")
    if mt:
        return {"media_type": mt}

    if state.get("video_url"):
        return {"media_type": "video"}

    path = state.get("local_file_path", "")
    ext = os.path.splitext(path)[1].lower()
    if ext in {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}:
        return {"media_type": "image"}
    if ext == ".pdf":
        return {"media_type": "pdf"}
    if ext in {".mp3", ".wav", ".m4a", ".flac", ".ogg"}:
        return {"media_type": "audio"}
    if ext in {".mp4", ".mov", ".mkv", ".webm"}:
        return {"media_type": "video"}
    return {"media_type": "unknown", "errors": [f"Unsupported media: {path}"]}
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33


# -----------------------------------------------------------
# INDEXER (video) — Azure VI in cloud, Whisper in local
# -----------------------------------------------------------
def index_video_node(state: VideoAuditState) -> Dict[str, Any]:
    video_url = state.get("video_url")
    video_id = state.get("video_id") or f"vid_{uuid.uuid4().hex[:8]}"
    local_file = state.get("local_file_path")
<<<<<<< HEAD

    with logfire.span("indexer_node", local_mock=USE_LOCAL_MOCK, video_url=video_url, local_file=local_file):
        logger.info(f"[Indexer] local_mock={USE_LOCAL_MOCK} url={video_url} file={local_file}")
        dl_name = f"temp_audit_{video_id}.mp4"
        try:
            if USE_LOCAL_MOCK:
                if video_url:
                    if "youtube.com" not in video_url and "youtu.be" not in video_url:
                        raise Exception("Only YouTube URLs supported.")
                    import yt_dlp
                    cookie_paths = [
                        "/app/backend/data/cookies.txt",   # Docker
                        "backend/data/cookies.txt",        # Host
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

                logfire.info("Indexer (local mock) complete", transcript_chars=len(transcript))
                return {
                    "transcript": transcript,
                    "ocr_text": [],
                    "video_metadata": {"platform": "local_whisper", "source": video_id},
                }

            # cloud path
            vi = VideoIndexerService()
            if video_url:
                if "youtube.com" not in video_url and "youtu.be" not in video_url:
                    raise Exception("Only YouTube URLs supported for remote video.")
                local_path = vi.download_youtube_video(video_url, output_path=dl_name)
=======
    logger.info(f"[Indexer] local_mock={USE_LOCAL_MOCK} url={video_url} file={local_file}")

    dl_name = f"temp_audit_{video_id}.mp4"

    try:
        # ---- LOCAL MOCK PATH: download + Whisper ----
        if USE_LOCAL_MOCK:
            if video_url:
                if "youtube.com" not in video_url and "youtu.be" not in video_url:
                    raise Exception("Only YouTube URLs supported.")
                import yt_dlp
                yt_opts = {"format": "best", "outtmpl": dl_name, "quiet": True}
                with yt_dlp.YoutubeDL(yt_opts) as ydl:
                    ydl.download([video_url])
                local_path = dl_name
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
            elif local_file:
                local_path = local_file
            else:
                raise Exception("No video_url or local_file_path.")

<<<<<<< HEAD
            azure_id = vi.upload_video(local_path, video_name=video_id)
            if video_url and os.path.exists(local_path):
                os.remove(local_path)

            raw = vi.wait_for_processing(azure_id)
            data = vi.extract_data(raw)
            logfire.info("Indexer (Azure VI) complete", azure_id=azure_id, transcript_chars=len(data.get("transcript", "")))
            return data
        except Exception as e:
            logfire.error(f"Indexer failed: {e}")
            return {"errors": [str(e)], "final_status": "FAIL", "transcript": "", "ocr_text": []}
=======
            svc = AudioService(model_size="base")
            wav = svc.extract_audio_from_video(local_path)
            try:
                transcript = svc.transcribe_audio(wav)
            finally:
                if os.path.exists(wav):
                    os.remove(wav)
            if video_url and os.path.exists(dl_name):
                os.remove(dl_name)

            return {
                "transcript": transcript,
                "ocr_text": [],
                "video_metadata": {"platform": "local_whisper", "source": video_id},
            }

        # ---- CLOUD PATH: Azure Video Indexer ----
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
        return vi.extract_data(raw)

    except Exception as e:
        logger.error(f"Indexer failed: {e}")
        return {"errors": [str(e)], "final_status": "FAIL", "transcript": "", "ocr_text": []}
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33


# -----------------------------------------------------------
# OCR
# -----------------------------------------------------------
def ocr_node(state: VideoAuditState) -> Dict[str, Any]:
    path = state.get("local_file_path")
    mt = state.get("media_type")
<<<<<<< HEAD
    with logfire.span("ocr_node", media_type=mt, path=path):
        try:
            svc = OCRService()
            text = svc.extract_text_from_image(path) if mt == "image" else svc.extract_text_from_pdf(path)
            logfire.info(f"OCR extracted {len(text)} chars", chars=len(text), preview=text[:120])
            return {
                "ocr_text": [text] if text else [],
                "transcript": "",
                "video_metadata": {"platform": mt, "source": os.path.basename(path or "")},
            }
        except Exception as e:
            logfire.error(f"OCR failed: {e}")
            return {"errors": [str(e)], "final_status": "FAIL", "ocr_text": [], "transcript": ""}
=======
    logger.info(f"[OCR] type={mt} path={path}")
    try:
        svc = OCRService()
        text = svc.extract_text_from_image(path) if mt == "image" else svc.extract_text_from_pdf(path)
        return {
            "ocr_text": [text] if text else [],
            "transcript": "",
            "video_metadata": {"platform": mt, "source": os.path.basename(path or "")},
        }
    except Exception as e:
        logger.error(f"OCR failed: {e}")
        return {"errors": [str(e)], "final_status": "FAIL", "ocr_text": [], "transcript": ""}
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33


# -----------------------------------------------------------
# AUDIO
# -----------------------------------------------------------
def audio_node(state: VideoAuditState) -> Dict[str, Any]:
    path = state.get("local_file_path")
    mt = state.get("media_type")
<<<<<<< HEAD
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
            logfire.info(f"Whisper transcribed {len(transcript)} chars", chars=len(transcript), preview=transcript[:120])
            return {
                "transcript": transcript,
                "ocr_text": [],
                "video_metadata": {"platform": mt, "source": os.path.basename(path or "")},
            }
        except Exception as e:
            logfire.error(f"Audio failed: {e}")
            return {"errors": [str(e)], "final_status": "FAIL", "transcript": "", "ocr_text": []}


# -----------------------------------------------------------
# LOCAL AUDITOR — Grow
# -----------------------------------------------------------
import re as _re
import json as _json

_LOCAL_VECTOR_STORE = None
_LOCAL_LLM = None


def _get_local_store():
    """Lazy-load ChromaDB index built by build_local_index.py."""
    global _LOCAL_VECTOR_STORE
    if _LOCAL_VECTOR_STORE is None:
        from langchain_huggingface import HuggingFaceEmbeddings
        from langchain_chroma import Chroma
        index_dir = os.getenv("LOCAL_INDEX_DIR", "local_index")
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
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise Exception("GROQ_API_KEY not set in .env")
        model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        _LOCAL_LLM = ChatGroq(
            model=model,
            temperature=0,
            api_key=api_key,
        )
    return _LOCAL_LLM


def _local_audit(transcript: str, ocr_text: list) -> Dict[str, Any]:
    """
    Local RAG audit with Groq LLM:
      1. Query local ChromaDB with transcript/OCR text
      2. Feed top-3 rule chunks + content to Groq (llama-3.3-70b-versatile)
      3. Parse JSON response
    """
    combined = f"{transcript} {' '.join(ocr_text)}".strip()
    if not combined:
        return {
            "final_status": "FAIL",
            "final_report": "No content to audit.",
            "compliance_results": [],
        }

    # 1) Retrieval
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

    # 2) Groq LLM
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
VIDEO METADATA: {'transcript present' if transcript else 'ocr only'}
TRANSCRIPT: {transcript}
ON-SCREEN TEXT (OCR): {ocr_text}
"""

    try:
        llm = _get_local_llm()
        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message),
        ])
        content = response.content

        if "```" in content:
            m = _re.search(r"```(?:json)?(.*?)```", content, _re.DOTALL)
            if m:
                content = m.group(1)

        data = _json.loads(content.strip())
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
=======
    logger.info(f"[Audio] type={mt} path={path}")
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
        return {
            "transcript": transcript,
            "ocr_text": [],
            "video_metadata": {"platform": mt, "source": os.path.basename(path or "")},
        }
    except Exception as e:
        logger.error(f"Audio failed: {e}")
        return {"errors": [str(e)], "final_status": "FAIL", "transcript": "", "ocr_text": []}


# -----------------------------------------------------------
# LOCAL AUDITOR — simple keyword rules (no Azure)
# -----------------------------------------------------------
def _local_audit(transcript: str, ocr_text: list) -> Dict[str, Any]:
    combined = f"{transcript} {' '.join(ocr_text)}".lower()

    # Naive rule set — edit freely to match your compliance guide
    rules = {
        "guaranteed": ("Misleading Claims", "CRITICAL", "Absolute guarantee language detected."),
        "100%": ("Misleading Claims", "CRITICAL", "Absolute percentage claim detected."),
        "miracle": ("Misleading Claims", "WARNING", "Miracle-cure wording detected."),
        "free money": ("Financial Misleading", "CRITICAL", "Fraud-adjacent phrasing detected."),
        "cure": ("Health Misleading", "CRITICAL", "'Cure' claim detected (needs substantiation)."),
        "fake": ("Content Integrity", "WARNING", "Suspicious phrasing detected."),
    }

    issues = []
    for kw, (cat, sev, desc) in rules.items():
        if kw in combined:
            issues.append({
                "category": cat,
                "severity": sev,
                "description": f"{desc} (matched: '{kw}')",
                "timestamp": None,
            })

    status = "FAIL" if issues else "PASS"
    report = (
        f"Local mock audit scanned {len(combined)} chars. "
        f"Violations: {len(issues)}."
    )
    return {
        "compliance_results": issues,
        "final_status": status,
        "final_report": report,
    }
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33


# -----------------------------------------------------------
# AUDITOR — routes to local mock or Azure RAG
# -----------------------------------------------------------
def audit_content_node(state: VideoAuditState) -> Dict[str, Any]:
<<<<<<< HEAD
    with logfire.span("auditor_node", local_mock=USE_LOCAL_MOCK):
        logger.info(f"[Auditor] local_mock={USE_LOCAL_MOCK}")
        transcript = state.get("transcript") or ""
        ocr_text = state.get("ocr_text") or []

        if not transcript and not ocr_text:
            logfire.warning("Auditor: no content")
            return {"final_status": "FAIL", "final_report": "No content to audit."}

        # ---- LOCAL MOCK ----
        if USE_LOCAL_MOCK:
            result = _local_audit(transcript, ocr_text)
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
            azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYEMENT", "text-embedding-3-small"),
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
                response = llm.invoke([
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_message),
                ])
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
=======
    logger.info(f"[Auditor] local_mock={USE_LOCAL_MOCK}")
    transcript = state.get("transcript") or ""
    ocr_text = state.get("ocr_text") or []

    if not transcript and not ocr_text:
        return {"final_status": "FAIL", "final_report": "No content to audit."}

    # ---- LOCAL MOCK ----
    if USE_LOCAL_MOCK:
        return _local_audit(transcript, ocr_text)

    # ---- CLOUD (Azure OpenAI + Azure Search) ----
    llm = AzureChatOpenAI(
        azure_deployment=os.environ.get("AZURE_OPENAI_DEPLOYMENT"),
        openai_api_version=os.environ.get("AZURE_OPENAI_API_VERSION"),
        temperature=0.0,
    )

    embeddings = AzureOpenAIEmbeddings(
        azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYEMENT", "text-embedding-3-small"),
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
        response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_message)])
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
>>>>>>> 17ecfea27a81c8875e2ac9d4363c3add6968ed33
