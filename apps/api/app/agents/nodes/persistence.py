from __future__ import annotations

from app.agents.state import AgentState
from app.services.chat_service import create_message
from app.services.document_service import build_document_input_payload, create_document_draft


def persistence_node(state: AgentState) -> dict:
    db = state["db"]
    response_type = state.get("response_type") or "error"
    action = state.get("action") or "error"
    assistant_text = state.get("assistant_message_text") or {
        "answer": state.get("reasoning_summary") or "I could not complete that request.",
        "question": "\n".join(state.get("follow_up_questions", [])) or "More information is required.",
        "document": "Your document has been successfully generated.",
        "error": state.get("error") or "AI service temporarily unavailable. Please retry.",
    }.get(response_type, "I could not complete that request.")

    download_url = state.get("download_url")
    pdf_path = state.get("pdf_path")
    draft_id = state.get("draft_id")

    if state.get("template_id") and state.get("rendered_html") and download_url and pdf_path:
        draft = create_document_draft(
            db,
            user_id=state["user_id"],
            template_id=state["template_id"],
            title=state.get("document_title") or state.get("template_name") or "Legal Document",
            input_json=build_document_input_payload(
                extracted_data=state.get("extracted_data"),
                clause_plan=state.get("clause_plan"),
                download_url=download_url,
                file_path=pdf_path,
                assumptions=state.get("assumptions"),
            ),
            rendered_html=state["rendered_html"],
            status="generated",
        )
        draft_id = draft.id

    metadata = {
        "intent": state.get("intent"),
        "response_type": response_type,
        "document_type": state.get("template_name") or state.get("document_type"),
        "jurisdiction": state.get("jurisdiction", "India"),
        "download_url": download_url,
        "draft_id": draft_id,
        "missing_fields": state.get("missing_fields", []),
        "follow_up_questions": state.get("follow_up_questions", []),
    }
    assistant_message = create_message(
        db,
        thread_id=state["thread_id"],
        role="assistant",
        content=assistant_text,
        citations_json=[{"type": "agent_metadata", "metadata": metadata}],
        moderation_json={
            "action": action,
            "error": state.get("error"),
            "assumptions": state.get("assumptions", []),
        },
    )

    return {
        "assistant_message_id": assistant_message.id,
        "download_url": download_url,
        "pdf_path": pdf_path,
        "draft_id": draft_id,
    }
