from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.models.core import ContactLead
from app.schemas.public import ContactLeadCreate
from app.services.template_service import list_seeded_templates
from app.utils.errors import NotFoundError
from app.utils.responses import success_response

router = APIRouter()


@router.post("/contact")
async def create_contact_lead(payload: ContactLeadCreate, db: Session = Depends(get_db)) -> dict:
    lead = ContactLead(
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=payload.email,
        phone=payload.phone,
        message=payload.message,
        source_page=payload.source_page,
    )
    db.add(lead)
    db.commit()
    return success_response({"id": lead.id, "status": lead.status})


@router.get("/public/faq")
async def get_faq() -> dict:
    return success_response(
        {
            "items": [
                {
                    "question": "Can Turn2Law generate legal documents?",
                    "answer": "Yes. The MVP supports guided document generation for selected templates through the chat workflow.",
                }
            ]
        }
    )


@router.get("/public/services")
async def get_public_services() -> dict:
    return success_response({"items": ["Legal guidance chat", "Document generation"]})


@router.get("/public/services/{slug}")
async def get_public_service(slug: str) -> dict:
    return success_response({"slug": slug})


@router.get("/public/document-templates")
async def get_public_document_templates(db: Session = Depends(get_db)) -> dict:
    templates = list_seeded_templates(db)
    db.commit()
    return success_response(
        {
            "items": [
                {"slug": template.slug, "name": template.name, "category": template.category}
                for template in templates
            ]
        }
    )


@router.get("/public/document-templates/{slug}")
async def get_public_document_template(slug: str, db: Session = Depends(get_db)) -> dict:
    templates = {template.slug: template for template in list_seeded_templates(db)}
    db.commit()
    template = templates.get(slug)
    if not template:
        raise NotFoundError("Template not found.")
    return success_response(
        {
            "slug": template.slug,
            "name": template.name,
            "category": template.category,
            "schema": template.schema_json,
        }
    )
