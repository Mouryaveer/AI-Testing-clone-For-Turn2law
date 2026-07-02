from __future__ import annotations

import logging
from typing import Any

from app.agents.rules import extract_document_data
from app.agents.state import AgentState
from app.core.logging import get_logger, log_event
from app.services.llm_service import llm_service
from app.services.template_service import resolve_runtime_template_by_document_type

logger = get_logger(__name__)


def _conversation_text(messages: list[Any]) -> str:
    return "\n".join(f"{getattr(message, 'type', 'message')}: {message.content}" for message in messages[-10:])


def resolve_document_template(state: AgentState) -> dict:
    runtime_template = resolve_runtime_template_by_document_type(state["db"], state.get("document_type"))
    if not runtime_template:
        return {
            "response_type": "question",
            "action": "collect_document_type",
            "follow_up_questions": ["Which document would you like to generate?"],
            "missing_fields": ["document_type"],
            "error": "Template not found for requested document type.",
        }

    return {
        "template_id": runtime_template["template_id"],
        "template_slug": runtime_template["slug"],
        "template_name": runtime_template["name"],
        "template_body": runtime_template["body"],
        "required_schema": runtime_template["schema"],
        "required_fields_meta": runtime_template.get("fields", []),
        "document_type": runtime_template["name"],
    }


def _apply_field_defaults(
    extracted: dict[str, Any],
    req_schema: dict[str, Any],
    field_meta: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[str]]:
    data = dict(extracted)
    assumptions: list[str] = []
    lookup = _field_meta_lookup(field_meta)

    for field_name in req_schema:
        if data.get(field_name):
            continue
        default_value = lookup.get(field_name, {}).get("default_value")
        if default_value:
            data[field_name] = default_value
            assumptions.append(f"{lookup.get(field_name, {}).get('label') or field_name} defaulted to {default_value}.")

    if "jurisdiction" in req_schema and not data.get("jurisdiction"):
        data["jurisdiction"] = "India"
        assumptions.append("Jurisdiction defaulted to India.")

    return data, assumptions


def extract_data(state: AgentState) -> dict:
    messages = state.get("messages", [])
    req_schema = state.get("required_schema") or {}
    field_meta = state.get("required_fields_meta") or []
    doc_type = state.get("template_name") or state.get("document_type") or "Legal Document"
    existing_data = dict(state.get("extracted_data") or {})

    if not req_schema:
        return {
            "error": "No active template schema was resolved for this document request.",
            "response_type": "error",
            "assistant_message_text": "I could not find a supported document template for that request.",
        }

    if not llm_service.enabled:
        extracted = extract_document_data(
            messages,
            req_schema,
            doc_type,
            current_data=existing_data,
            field_definitions=field_meta,
            fill_defaults=False,
        )
        extracted, assumptions = _apply_field_defaults(extracted, req_schema, field_meta)
        missing_fields = [field for field in req_schema if not extracted.get(field)]
        return {
            "extracted_data": extracted,
            "missing_fields": missing_fields,
            "follow_up_questions": _build_follow_up_questions(missing_fields, field_meta),
            "assumptions": assumptions,
        }

    data_properties = {field: {"type": "string"} for field in req_schema}
    schema = {
        "title": "DocumentExtraction",
        "type": "object",
        "properties": {
            "extracted_data": {
                "type": "object",
                "properties": data_properties,
                "required": [],
                "additionalProperties": False,
            },
            "missing_fields": {
                "type": "array",
                "items": {"type": "string", "enum": list(req_schema.keys())},
            },
            "follow_up_questions": {"type": "array", "items": {"type": "string"}},
            "assumptions": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["extracted_data", "missing_fields", "follow_up_questions", "assumptions"],
        "additionalProperties": False,
    }

    system_prompt = (
        "You extract structured drafting inputs for Indian legal documents. "
        "Use only facts present in the conversation. "
        "Do not invent party names, dates, fees, or commercial terms. "
        "If a field is not stated, leave it blank and include it in missing_fields. "
        "You may assume jurisdiction is India when no other governing law is mentioned, and record that assumption."
    )
    user_prompt = (
        f"Document type: {doc_type}\n"
        f"Required fields: {req_schema}\n"
        f"Existing extracted data: {existing_data}\n"
        f"Conversation:\n{_conversation_text(messages)}\n\n"
        "Return the structured extraction result."
    )

    try:
        result = llm_service.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema=schema,
            temperature=0.0,
        )
    except Exception as exc:
        log_event(logger, logging.ERROR, "document_extraction_failed", error=str(exc))
        extracted = extract_document_data(
            messages,
            req_schema,
            doc_type,
            current_data=existing_data,
            field_definitions=field_meta,
            fill_defaults=False,
        )
        extracted, assumptions = _apply_field_defaults(extracted, req_schema, field_meta)
        missing_fields = [field for field in req_schema if not extracted.get(field)]
        return {
            "extracted_data": extracted,
            "missing_fields": missing_fields,
            "follow_up_questions": _build_follow_up_questions(missing_fields, field_meta),
            "assumptions": assumptions,
        }

    extracted_data = {**existing_data, **result["extracted_data"]}
    extracted_data, default_assumptions = _apply_field_defaults(extracted_data, req_schema, field_meta)
    for assumption in default_assumptions:
        if assumption not in result["assumptions"]:
            result["assumptions"].append(assumption)

    missing_fields = [field for field in req_schema if not extracted_data.get(field)]
    return {
        "extracted_data": extracted_data,
        "missing_fields": missing_fields,
        "follow_up_questions": _build_follow_up_questions(missing_fields, field_meta),
        "assumptions": result["assumptions"],
    }


def _field_meta_lookup(field_meta: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {field["name"]: field for field in field_meta if field.get("name")}


def _build_follow_up_questions(missing_fields: list[str], field_meta: list[dict[str, Any]]) -> list[str]:
    lookup = _field_meta_lookup(field_meta)
    prompts: list[str] = []
    for field_name in missing_fields:
        field = lookup.get(field_name, {})
        label = field.get("label") or field_name.replace("_", " ").title()
        placeholder = field.get("placeholder")
        if placeholder:
            prompts.append(f"What is the {label.lower()}? Example: {placeholder}")
        else:
            prompts.append(f"What is the {label.lower()}?")
    return prompts


def missing_info_handler(state: AgentState) -> dict:
    missing = state.get("missing_fields", [])
    field_meta = state.get("required_fields_meta") or []

    if not missing:
        return {}

    follow_up_questions = state.get("follow_up_questions") or _build_follow_up_questions(missing, field_meta)
    log_event(
        logger,
        logging.INFO,
        "missing_information_requested",
        document_type=state.get("template_name") or state.get("document_type") or "document",
        fields=missing,
    )
    return {
        "response_type": "question",
        "action": "collect_document_inputs",
        "follow_up_questions": follow_up_questions,
    }
