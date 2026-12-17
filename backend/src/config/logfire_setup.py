import os
import logging
import logfire

logger = logging.getLogger("logfire-setup")


def setup_logfire(app=None) -> None:
    """
    Configure Logfire observability.

    - If LOGFIRE_TOKEN is set: sends traces to Logfire cloud.
    - If LOGFIRE_TOKEN is missing: stays silent locally (no crash).

    Auto-instruments (when available):
      - FastAPI (pass `app` to instrument routes)
      - httpx (Azure calls)
      - requests (yt-dlp / VI)
      - system metrics (CPU/RAM)
    """
    token = os.getenv("LOGFIRE_TOKEN")
    service_name = os.getenv("LOGFIRE_SERVICE_NAME", "brand-guardian")

    logfire.configure(
        token=token if token else None,
        service_name=service_name,
        send_to_logfire="if-token-present",
        console=False,  # no noisy spans to stdout; keep stdlib logging for terminal
    )

    # Instrument outbound HTTP
    logfire.instrument_httpx()
    logfire.instrument_requests()

    # Instrument FastAPI only if app instance is provided
    if app is not None:
        logfire.instrument_fastapi(app)

    # System metrics (CPU, RAM) — lightweight, safe
    try:
        logfire.instrument_system_metrics()
    except Exception as e:
        logger.debug(f"system metrics instrumentation skipped: {e}")

    # Optional LangChain/LangGraph instrumentation if the package exists
    try:
        from opentelemetry.instrumentation.langchain import LangchainInstrumentor
        LangchainInstrumentor().instrument()
        logger.info("LangChain auto-instrumentation enabled")
    except Exception as e:
        logger.debug(f"LangChain instrumentation skipped: {e}")

    # Bridge stdlib logging → Logfire WITHOUT killing terminal logs
    root = logging.getLogger()
    if not any(isinstance(h, logfire.LogfireLoggingHandler) for h in root.handlers):
        root.addHandler(logfire.LogfireLoggingHandler())

    if token:
        logger.info(f"Logfire configured → service={service_name} (cloud)")
    else:
        logger.info("Logfire configured → LOCAL only (no token, traces not sent)")