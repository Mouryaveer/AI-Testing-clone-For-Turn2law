from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from sqlalchemy.orm import Session


class AgentState(TypedDict, total=False):
    db: Session
    thread_id: str
    user_id: str
    jurisdiction: str
    latest_user_message: str
    messages: Annotated[list[BaseMessage], operator.add]

    intent: str
    action: str
    response_type: str
    confidence: float
    case_category: str | None

    document_type: str | None
    template_id: str | None
    template_slug: str | None
    template_name: str | None
    template_body: str | None
    required_schema: dict[str, Any]
    required_fields_meta: list[dict[str, Any]]

    extracted_data: dict[str, Any]
    missing_fields: list[str]
    follow_up_questions: list[str]
    assumptions: list[str]
    llm_failure_reason: str | None
    llm_failure_message: str | None
    llm_failure_point: str | None
    llm_failure_detail: str | None
    llm_failure_next_steps: list[str]

    reasoning_title: str | None
    reasoning_summary: str | None
    reasoning_points: list[str]
    next_steps: list[str]
    risk_notes: list[str]
    disclaimer: str

    clause_plan: list[dict[str, Any]]
    document_title: str | None
    document_sections: list[dict[str, Any]]
    document_text: str | None
    document_preview: str | None
    rendered_html: str | None

    pdf_bytes: bytes | None
    pdf_path: str | None
    download_url: str | None
    draft_id: str | None
    assistant_message_id: str | None
    assistant_message_text: str
    response_payload: dict[str, Any]
    error: str | None
    retrieved_context: list[str]
