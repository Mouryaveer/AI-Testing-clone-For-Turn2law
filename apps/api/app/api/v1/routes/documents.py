from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.chat import DocumentGenerateRequest
from app.services.chat_flow_service import process_chat_message
from app.services.document_service import list_document_drafts, require_document_draft
from app.services.template_service import list_seeded_templates
from app.utils.errors import NotFoundError
from app.utils.responses import success_response

router = APIRouter()


@router.get("/document-templates")
async def list_document_templates_route(db: Session = Depends(get_db)) -> dict:
    templates = list_seeded_templates(db)
    db.commit()
    return success_response(
        {
            "items": [
                {
                    "id": template.id,
                    "slug": template.slug,
                    "name": template.name,
                    "category": template.category,
                    "schema": template.schema_json,
                }
                for template in templates
            ]
        }
    )


@router.get("/document-templates/{slug}")
async def get_document_template_route(slug: str, db: Session = Depends(get_db)) -> dict:
    templates = {template.slug: template for template in list_seeded_templates(db)}
    db.commit()
    template = templates.get(slug)
    if not template:
        raise NotFoundError("Template not found.")
    return success_response(
        {
            "id": template.id,
            "slug": template.slug,
            "name": template.name,
            "category": template.category,
            "schema": template.schema_json,
        }
    )


@router.post("/documents/generate")
async def generate_document_route(payload: DocumentGenerateRequest, db: Session = Depends(get_db)) -> dict:
    templates = {template.slug: template for template in list_seeded_templates(db)}
    db.commit()
    template = templates.get(payload.template_slug)
    if not template:
        raise NotFoundError("Template not found.")

    details = "\n".join(f"{key}: {value}" for key, value in payload.input_json.items() if value)
    prompt = (
        f"Generate a {template.name}.\n"
        f"Template slug: {template.slug}\n"
        "Structured details:\n"
        f"{details}"
    )
    return process_chat_message(
        db,
        requested_thread_id=payload.thread_id or payload.template_slug,
        content=prompt,
        user_id=payload.user_id,
    )


@router.get("/documents")
async def list_documents_route(user_id: str | None = None, db: Session = Depends(get_db)) -> dict:
    documents = list_document_drafts(db, user_id=user_id)
    return success_response(
        {
            "items": [
                {
                    "id": document.id,
                    "title": document.title,
                    "status": document.status,
                    "template_id": document.template_id,
                    "input_json": document.input_json,
                    "rendered_html": document.rendered_html,
                    "created_at": document.created_at,
                }
                for document in documents
            ]
        }
    )


@router.get("/documents/{document_id}")
async def get_document_route(document_id: str, db: Session = Depends(get_db)) -> dict:
    document = require_document_draft(db, document_id)
    return success_response(
        {
            "id": document.id,
            "title": document.title,
            "status": document.status,
            "template_id": document.template_id,
            "input_json": document.input_json,
            "rendered_html": document.rendered_html,
            "created_at": document.created_at,
        }
    )
