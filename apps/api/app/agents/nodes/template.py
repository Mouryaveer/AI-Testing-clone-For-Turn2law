from __future__ import annotations

import re
from jinja2 import Template

from app.agents.state import AgentState


def _serialize_document_text(document_title: str, sections: list[dict[str, object]]) -> str:
    blocks = [document_title]
    for index, section in enumerate(sections, start=1):
        heading = str(section.get("heading") or f"Section {index}")
        blocks.append(f"{index}. {heading}")
        for paragraph in section.get("paragraphs", []):
            clean = re.sub(r"<br\s*/?>", "\n", str(paragraph), flags=re.IGNORECASE)
            clean = re.sub(r"<[^>]+>", "", clean)
            if clean.strip():
                blocks.append(clean.strip())
    return "\n\n".join(blocks)


def render_template(state: AgentState) -> dict:
    data = dict(state.get("extracted_data", {}))
    raw_template = state.get("template_body")
    sections = state.get("clause_plan", [])
    template_name = state.get("template_name") or state.get("document_type") or "Legal Document"
    jurisdiction = data.get("jurisdiction") or state.get("jurisdiction") or "India"
    disclaimer = (
        "This draft is generated for general informational use and should be reviewed by a qualified advocate "
        "before execution."
    )

    if not raw_template:
        return {
            "response_type": "error",
            "error": "Template body missing for document generation.",
            "assistant_message_text": "I could not render the requested document because the template is unavailable.",
        }

    template = Template(raw_template)
    document_title = f"{template_name} - Draft"
    render_context = {
        **data,
        "sections": sections,
        "document_title": document_title,
        "jurisdiction": jurisdiction,
        "disclaimer": disclaimer,
    }
    rendered = template.render(**render_context)
    document_text = _serialize_document_text(document_title, sections)
    document_preview = document_text[:800].strip()

    return {
        "document_title": document_title,
        "document_sections": sections,
        "document_text": document_text,
        "document_preview": document_preview,
        "rendered_html": rendered,
        "disclaimer": disclaimer,
    }
