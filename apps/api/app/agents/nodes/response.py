from __future__ import annotations

from app.agents.state import AgentState


def response_node(state: AgentState) -> dict:
    response_type = state.get("response_type") or "error"

    if response_type == "document":
        payload = {
            "message": "Your document has been successfully generated.",
            "type": "document",
            "download_url": state.get("download_url"),
            "preview": state.get("document_preview") or "",
        }
    elif response_type == "question":
        payload = {
            "type": "question",
            "questions": state.get("follow_up_questions", []),
        }
    elif response_type == "answer":
        payload = {
            "type": "answer",
            "content": state.get("assistant_message_text") or state.get("reasoning_summary") or "",
            "disclaimer": state.get("disclaimer")
            or "This is general legal information, not legal advice.",
        }
    else:
        payload = {
            "error": "AI service temporarily unavailable. Please retry.",
        }

    return {"response_payload": payload}
