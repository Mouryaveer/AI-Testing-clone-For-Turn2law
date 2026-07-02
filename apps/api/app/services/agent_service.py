from __future__ import annotations

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.agents.legal_agent import legal_agent_app
from app.core.logging import get_logger, log_event

logger = get_logger(__name__)


def execute_legal_agent(
    db: Session,
    *,
    thread_id: str,
    user_id: str,
    jurisdiction: str,
    latest_user_message: str,
    messages: list,
) -> dict[str, Any]:
    log_event(logger, logging.INFO, "agent_triggered", thread_id=thread_id, message_count=len(messages))

    initial_state = {
        "db": db,
        "thread_id": thread_id,
        "user_id": user_id,
        "jurisdiction": jurisdiction,
        "latest_user_message": latest_user_message,
        "messages": messages,
        "intent": "",
        "action": "",
        "response_type": "",
        "confidence": 0.0,
        "case_category": None,
        "document_type": None,
        "template_id": None,
        "template_slug": None,
        "template_name": None,
        "template_body": None,
        "required_schema": {},
        "required_fields_meta": [],
        "extracted_data": {},
        "missing_fields": [],
        "follow_up_questions": [],
        "assumptions": [],
        "llm_failure_reason": None,
        "llm_failure_message": None,
        "llm_failure_point": None,
        "llm_failure_detail": None,
        "llm_failure_next_steps": [],
        "reasoning_title": None,
        "reasoning_summary": None,
        "reasoning_points": [],
        "next_steps": [],
        "risk_notes": [],
        "disclaimer": "",
        "clause_plan": [],
        "document_title": None,
        "document_sections": [],
        "document_text": None,
        "document_preview": None,
        "rendered_html": None,
        "pdf_bytes": None,
        "pdf_path": None,
        "download_url": None,
        "draft_id": None,
        "assistant_message_id": None,
        "assistant_message_text": "",
        "response_payload": {},
        "error": None,
    }
    return legal_agent_app.invoke(initial_state)
