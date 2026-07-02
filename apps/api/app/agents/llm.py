import os
import logging

from app.core.config import settings
from app.core.logging import get_logger, log_event
from app.utils.errors import DependencyError

logger = get_logger(__name__)


def get_llm():
    from google import genai

    if not settings.use_llm:
        log_event(logger, logging.INFO, "llm_disabled", provider="gemini")
        raise DependencyError("External LLM is disabled; using rules/agent fallback.")

    api_key = settings.google_ai_api_key or os.getenv("GOOGLE_AI_API_KEY")
    if not api_key:
        log_event(logger, logging.ERROR, "api_key_missing", provider="gemini", setting="GOOGLE_AI_API_KEY")
        raise DependencyError("GOOGLE_AI_API_KEY is not configured.")

    try:
        return genai.Client(
            api_key=api_key,
        )
    except Exception as exc:
        log_event(logger, logging.ERROR, "llm_client_init_failed", provider="gemini", error=str(exc))
        raise DependencyError("Unable to initialize external LLM client.") from exc
