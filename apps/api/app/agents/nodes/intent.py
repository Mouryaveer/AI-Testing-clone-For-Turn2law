from __future__ import annotations

import logging

from app.agents.rules import detect_document_type, detect_intent_from_text, is_simple_greeting, latest_human_text
from app.agents.state import AgentState
from app.core.logging import get_logger, log_event
from app.services.llm_service import llm_service
from app.utils.template_catalog import get_template_definitions

logger = get_logger(__name__)


def detect_intent(state: AgentState) -> dict:
    messages = state.get("messages", [])
    last_msg = latest_human_text(messages)

    if is_simple_greeting(last_msg):
        payload = {
            "intent": "legal_question",
            "document_type": None,
            "case_category": None,
            "action": "greeting",
            "confidence": 1.0,
        }
        log_event(logger, logging.INFO, "intent_detected", source="rules", **payload)
        return payload

    if not llm_service.enabled:
        fallback = detect_intent_from_text(last_msg)
        if fallback.get("document_type") and not detect_document_type(last_msg):
            fallback["document_type"] = "Custom Legal Contract"
        fallback["confidence"] = 0.45
        fallback["case_category"] = None
        fallback["intent"] = "legal_question" if fallback["intent"] == "legal_guidance" else fallback["intent"]
        log_event(logger, logging.INFO, "intent_detected", source="rules", **fallback)
        return fallback

    supported_documents = ", ".join(item["name"] for item in get_template_definitions().values())
    schema = {
        "title": "IntentClassification",
        "type": "object",
        "properties": {
            "intent": {
                "type": "string",
                "enum": ["legal_question", "document_generation", "case_help"],
            },
            "document_type": {"type": "string"},
            "case_category": {"type": "string"},
            "action": {"type": "string"},
            "confidence": {"type": "number"},
        },
        "required": ["intent", "document_type", "case_category", "action", "confidence"],
        "additionalProperties": False,
    }
    system_prompt = (
        "You classify user requests for a legal AI agent. "
        "Use 'document_generation' when the user wants a draft, contract, agreement, letter, or other document. "
        "Use 'case_help' when the user is asking what to do in a dispute, complaint, filing, or case situation. "
        "Use 'legal_question' for explanatory legal Q&A. "
        "If the user wants a contract type not in the known list, map it to 'Custom Legal Contract'."
    )
    user_prompt = (
        f"Supported document families: {supported_documents}\n"
        f"Latest user message: {last_msg}\n"
        "Return only the structured classification."
    )

    try:
        result = llm_service.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema=schema,
            temperature=0.0,
        )
    except Exception as exc:
        log_event(logger, logging.ERROR, "intent_llm_failed", error=str(exc))
        issue = llm_service.current_issue() or {}
        fallback = detect_intent_from_text(last_msg)
        fallback["confidence"] = 0.4
        fallback["case_category"] = None
        fallback["intent"] = "legal_question" if fallback["intent"] == "legal_guidance" else fallback["intent"]
        fallback["llm_failure_reason"] = issue.get("code")
        fallback["llm_failure_message"] = issue.get("summary")
        fallback["llm_failure_point"] = issue.get("reasoning_point")
        fallback["llm_failure_detail"] = issue.get("detail")
        fallback["llm_failure_next_steps"] = issue.get("next_steps", [])
        return fallback

    document_type = result["document_type"].strip() if result["document_type"] else ""
    if result["intent"] == "document_generation" and not document_type:
        document_type = detect_document_type(last_msg) or "Custom Legal Contract"

    payload = {
        "intent": result["intent"],
        "document_type": document_type or None,
        "case_category": result["case_category"] or None,
        "action": result["action"] or result["intent"],
        "confidence": float(result["confidence"]),
    }
    log_event(logger, logging.INFO, "intent_detected", source="gemini", **payload)
    return payload
