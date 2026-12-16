import os
import logging
import logfire

logger = logging.getLogger("logfire-setup")


def setup_logfire() -> None:
    """
    Configure Logfire observability.

    - If LOGFIRE_TOKEN is set: sends traces to Logfire cloud.
    - If LOGFIRE_TOKEN is missing: stays silent locally (no crash).

    Auto-instruments:
      - FastAPI (every request/response)
      - httpx / requests (Azure calls, yt-dlp)
      - LangChain / LangGraph (every node)
      - Python logging (bridges stdlib logs into Logfire)
    """
    token = os.getenv("LOGFIRE_TOKEN")
    service_name = os.getenv("LOGFIRE_SERVICE_NAME", "brand-guardian")

    logfire.configure(
        token=token if token else None,
        service_name=service_name,
        send_to_logfire="if-token-present",   # silent if no token
        console=False,                         # disable noisy console spam
    )

    # ---- Auto-instrument common libraries ----
    logfire.instrument_fastapi()
    logfire.instrument_httpx()
    logfire.instrument_requests()
    logfire.instrument_system_metrics()   # CPU/RAM/threads (optional, lightweight)

    # Optional: instrument LangChain/LangGraph if available
    try:
        from opentelemetry.instrumentation.langchain import LangchainInstrumentor
        LangchainInstrumentor().instrument()
        logger.info("LangChain auto-instrumentation enabled")
    except Exception as e:
        logger.warning(f"LangChain instrumentation skipped: {e}")

    # Bridge Python logging → Logfire
    logging.basicConfig(handlers=[logfire.LogfireLoggingHandler()])
    logfire.instrument_logging()

    if token:
        logger.info(f"Logfire configured → service={service_name} (cloud)")
    else:
        logger.info("Logfire configured → LOCAL only (no token, traces not sent)")