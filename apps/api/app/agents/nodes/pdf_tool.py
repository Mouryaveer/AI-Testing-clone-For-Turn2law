from __future__ import annotations

import logging

from app.agents.state import AgentState
from app.core.logging import get_logger, log_event
from app.services.pdf_service import build_legal_pdf
from app.services.storage_service import persist_pdf_bytes

logger = get_logger(__name__)


def _generate_pdf_artifact(state: AgentState, pdf_bytes: bytes) -> dict:
    pdf_path, file_url = persist_pdf_bytes(
        pdf_bytes,
        prefix=state.get("template_slug") or "legal-document",
    )
    return {
        "pdf_bytes": pdf_bytes,
        "pdf_path": pdf_path,
        "download_url": file_url,
    }


def generate_pdf(state: AgentState) -> dict:
    sections = state.get("document_sections") or []
    document_title = state.get("document_title") or state.get("template_name") or "Legal Document"
    jurisdiction = state.get("extracted_data", {}).get("jurisdiction") or state.get("jurisdiction") or "India"

    if not sections:
        log_event(logger, logging.ERROR, "pdf_generation_failed", reason="missing_document_sections")
        return {
            "response_type": "error",
            "action": "pdf_generation_failed",
            "error": "AI service temporarily unavailable. Please retry.",
        }

    try:
        pdf_bytes = build_legal_pdf(
            title=document_title,
            subtitle=f"Jurisdiction: {jurisdiction}",
            sections=sections,
            disclaimer=state.get("disclaimer")
            or "This draft is generated for informational use and should be reviewed by a qualified advocate.",
        )
        artifact = _generate_pdf_artifact(state, pdf_bytes)
    except Exception as exc:
        log_event(logger, logging.ERROR, "pdf_generation_failed", error=str(exc))
        return {
            "response_type": "error",
            "action": "pdf_generation_failed",
            "error": "AI service temporarily unavailable. Please retry.",
        }

    return {
        **artifact,
        "response_type": "document",
        "action": "document_generation",
    }
