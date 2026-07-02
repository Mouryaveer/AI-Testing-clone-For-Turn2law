from __future__ import annotations

import logging
from typing import Any

from app.agents.rules import is_simple_greeting, latest_human_text
from app.agents.state import AgentState
from app.core.logging import get_logger, log_event
from app.services.ai.pipelines import run_navigator_stub
from app.services.llm_service import llm_service

logger = get_logger(__name__)

GENERAL_DISCLAIMER = (
    "This is general Indian legal information for guidance only, not formal legal advice. "
    "Please consult a licensed advocate before acting on it."
)


def _conversation_text(messages: list[Any]) -> str:
    return "\n".join(f"{getattr(message, 'type', 'message')}: {message.content}" for message in messages[-8:])


def _retrieved_context_text(items: list[str]) -> str:
    clean_items = [item.strip() for item in items if item and item.strip()]
    if not clean_items:
        return "No retrieved legal context was available."
    return "\n".join(f"{index}. {item}" for index, item in enumerate(clean_items, start=1))


def _resolve_llm_issue(state: AgentState) -> dict[str, Any] | None:
    if state.get("llm_failure_reason"):
        return {
            "code": state.get("llm_failure_reason"),
            "summary": state.get("llm_failure_message"),
            "reasoning_point": state.get("llm_failure_point"),
            "detail": state.get("llm_failure_detail"),
            "next_steps": state.get("llm_failure_next_steps", []),
        }
    return llm_service.current_issue()


def _ai_service_error(issue: dict[str, Any] | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "response_type": "error",
        "action": "ai_service_error",
        "error": "AI service temporarily unavailable. Please retry.",
    }
    if issue:
        payload.update(
            {
                "llm_failure_reason": issue.get("code"),
                "llm_failure_message": issue.get("summary"),
                "llm_failure_point": issue.get("reasoning_point"),
                "llm_failure_detail": issue.get("detail"),
                "llm_failure_next_steps": issue.get("next_steps", []),
            }
        )
    return payload


def _greeting_reasoning(state: AgentState) -> dict[str, Any]:
    summary = (
        "## Overview\n"
        "LawGPT can answer India-focused legal questions, help with case guidance, and generate formal legal drafts.\n\n"
        "## What You Can Ask\n"
        "- Ask a legal question about Indian law.\n"
        "- Describe a dispute or case situation for practical guidance.\n"
        "- Request a document such as an NDA, service agreement, employment agreement, or rental agreement."
    )
    return {
        "reasoning_title": "Greeting",
        "reasoning_summary": summary,
        "reasoning_points": [],
        "next_steps": [],
        "risk_notes": [],
        "disclaimer": GENERAL_DISCLAIMER,
        "assistant_message_text": summary,
        "response_type": "answer",
        "action": "greeting",
    }


def _compose_answer_text(
    *,
    summary: str,
    key_points: list[str],
    next_steps: list[str],
    disclaimer: str,
) -> str:
    parts: list[str] = [f"## Overview\n{summary.strip()}"]

    if key_points:
        points_block = "\n".join(f"- {point.strip()}" for point in key_points if point.strip())
        if points_block:
            parts.append(f"## Key Points\n{points_block}")

    if next_steps:
        steps_block = "\n".join(f"- {step.strip()}" for step in next_steps if step.strip())
        if steps_block:
            parts.append(f"## Next Steps\n{steps_block}")

    return "\n\n".join(parts)


def legal_reasoning_node(state: AgentState) -> dict[str, Any]:
    messages = state.get("messages", [])
    question = latest_human_text(messages)
    intent = state.get("intent") or "legal_question"
    navigator_result = run_navigator_stub(question, location_text=state.get("jurisdiction"))
    issue = _resolve_llm_issue(state)

    if state.get("action") == "greeting" or is_simple_greeting(question):
        log_event(logger, logging.INFO, "legal_reasoning_greeting")
        return _greeting_reasoning(state)

    if not llm_service.enabled:
        log_event(logger, logging.INFO, "legal_reasoning_error", reason="llm_disabled")
        return _ai_service_error(issue=issue)

    if state.get("llm_failure_reason"):
        log_event(logger, logging.INFO, "legal_reasoning_error", reason=state["llm_failure_reason"])
        return _ai_service_error(issue=issue)

    schema = {
        "title": "LegalReasoning",
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "summary": {"type": "string"},
            "key_points": {"type": "array", "items": {"type": "string"}},
            "next_steps": {"type": "array", "items": {"type": "string"}},
            "risk_notes": {"type": "array", "items": {"type": "string"}},
            "disclaimer": {"type": "string"},
        },
        "required": [
            "title",
            "summary",
            "key_points",
            "next_steps",
            "risk_notes",
            "disclaimer",
        ],
        "additionalProperties": False,
    }

    system_prompt = (
        "You are LawGPT, an India-focused legal assistant. "
        "Provide cautious, structured, practical guidance. "
        "Do not claim certainty or invent statutes, case names, or procedural guarantees. "
        "When facts are thin, say so clearly. "
        "Always include a disclaimer that this is general legal information and not formal legal advice."
    )
    user_prompt = (
        f"Jurisdiction: {state.get('jurisdiction', 'India')}\n"
        f"Intent: {intent}\n"
        f"Navigator classification: {navigator_result.classification}\n"
        f"Navigator confidence: {navigator_result.confidence}\n"
        f"Retrieved Indian legal context:\n{_retrieved_context_text(state.get('retrieved_context', []))}\n\n"
        f"Conversation:\n{_conversation_text(messages)}\n\n"
        "Return a concise but useful answer in the requested JSON schema. Ground the answer in the retrieved context where relevant. "
        "Use India-first guidance, headings, and practical next steps."
    )

    try:
        result = llm_service.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema=schema,
            temperature=0.1,
        )
    except Exception as exc:
        log_event(logger, logging.ERROR, "legal_reasoning_failed", error=str(exc))
        return _ai_service_error(issue=llm_service.current_issue())

    return {
        "reasoning_title": result["title"],
        "reasoning_summary": result["summary"],
        "reasoning_points": result["key_points"],
        "next_steps": result["next_steps"],
        "risk_notes": result["risk_notes"],
        "disclaimer": result["disclaimer"] or GENERAL_DISCLAIMER,
        "assistant_message_text": _compose_answer_text(
            summary=result["summary"],
            key_points=result["key_points"],
            next_steps=result["next_steps"],
            disclaimer=result["disclaimer"] or GENERAL_DISCLAIMER,
        ),
        "response_type": "answer",
        "action": intent,
    }
