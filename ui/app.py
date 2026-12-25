import os
import tempfile
import streamlit as st

import api_client as api

st.set_page_config(
    page_title="Brand Guardian AI",
    page_icon="🛡️",
    layout="wide",
)

# Sidebar: health
with st.sidebar:
    st.header("🛡️ Brand Guardian AI")
    h = api.health()
    if h.get("status") == "healthy":
        st.success("API: healthy")
    else:
        st.error(f"API: {h.get('status')} — {h.get('error', '')}")
    st.caption(f"API base: `{api.API_BASE_URL}`")

st.title("Brand Guardian AI — Compliance Auditor")

SEVERITY_UI = {
    "CRITICAL": ("error", "🔴 CRITICAL"),
    "WARNING": ("warning", "🟡 WARNING"),
    "INFO": ("info", "🔵 INFO"),
}


def render_result(result: dict):
    status = result.get("status", "UNKNOWN")
    issues = result.get("compliance_results", []) or []
    errors = result.get("errors", []) or []

    c1, c2, c3 = st.columns(3)
    c1.metric("Status", status)
    c2.metric("Violations", len(issues))
    c3.metric("Errors", len(errors))

    if status == "PASS":
        st.success("✅ PASS — no compliance violations detected.")
    elif status == "FAIL":
        st.error("❌ FAIL — violations detected.")
    else:
        st.warning(f"Status: {status}")

    if issues:
        st.subheader("Violations")
        for it in issues:
            sev = (it.get("severity") or "INFO").upper()
            kind, label = SEVERITY_UI.get(sev, ("info", sev))
            getattr(st, kind)(f"{label} — {it.get('category', '')}: {it.get('description', '')}")

    if errors:
        st.subheader("Processing Errors")
        for e in errors:
            st.code(str(e))

    dets = result.get("detections") or []
    if dets:
        st.subheader("Visual detections (YOLO11)")
        rows = [
            {
                "label": d.get("label"),
                "confidence": d.get("confidence"),
                "timestamp_s": d.get("timestamp"),
                "bbox": d.get("bbox"),
            }
            for d in dets
        ]
        st.dataframe(rows, use_container_width=True)

    st.subheader("Report")
    st.markdown(result.get("final_report") or "_No report_")

    if result.get("transcript_preview"):
        with st.expander("Transcript preview"):
            st.text(result["transcript_preview"])
    if result.get("ocr_preview"):
        with st.expander("OCR preview"):
            st.text(result["ocr_preview"])


tab_url, tab_file, tab_hist = st.tabs(["🎥 YouTube URL", "📁 Upload File", "🕘 History"])

# ---- YouTube ----
with tab_url:
    st.subheader("Audit a YouTube video")
    url = st.text_input("YouTube URL", value="https://youtu.be/dT7S75eYhcQ", placeholder="https://youtu.be/...")
    if st.button("Run Audit", type="primary", key="btn_url") and url:
        with st.spinner("Running audit (download → Whisper → audit)..."):
            try:
                res = api.audit_url(url)
                render_result(res)
            except Exception as e:
                st.error(f"Audit failed: {e}")

# ---- File ----
with tab_file:
    st.subheader("Audit an uploaded file")
    uploaded = st.file_uploader(
        "Upload media",
        type=["mp4", "mov", "mkv", "webm", "mp3", "wav", "m4a", "png", "jpg", "jpeg", "pdf"],
    )
    media_type = st.selectbox("Media type", ["video", "audio", "image", "pdf"])
    if st.button("Start Audit", type="primary", key="btn_file") and uploaded:
        tmp = os.path.join(tempfile.gettempdir(), uploaded.name)
        with open(tmp, "wb") as f:
            f.write(uploaded.getbuffer())
        try:
            job_id = api.audit_file(tmp, uploaded.name, media_type)
        except Exception as e:
            st.error(f"Upload failed: {e}")
            job_id = None

        if job_id:
            st.info(f"Job queued: `{job_id}`")
            status_box = st.empty()
            progress = st.progress(0)
            for job in api.wait_for_job(job_id):
                status_box.write(f"Status: **{job.get('status')}**")
                if job.get("status") == "processing":
                    progress.progress(50)
                if job.get("status") == "done":
                    progress.progress(100)
                    render_result(job.get("result", {}))
                    break
                if job.get("status") == "failed":
                    progress.empty()
                    st.error(f"Job failed: {job.get('error')}")
                    break

# ---- History ----
with tab_hist:
    st.subheader("Recent jobs")
    if st.button("Refresh", key="btn_refresh"):
        st.rerun()
    jobs = api.list_jobs()
    if not jobs:
        st.info("No jobs yet.")
    else:
        for j in jobs[:50]:
            with st.container(border=True):
                cols = st.columns([2, 1, 1, 2])
                cols[0].write(f"**{j.get('job_id', '')[:8]}** — {j.get('filename', 'youtube')}")
                cols[1].write(f"Type: {j.get('media_type', '?')}")
                cols[2].write(f"Status: {j.get('status', '?')}")
                cols[3].write(j.get("result", {}).get("status", "") if j.get("result") else "")
                if j.get("result"):
                    with st.expander("Details"):
                        render_result(j["result"])