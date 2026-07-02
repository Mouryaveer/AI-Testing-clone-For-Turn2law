from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import DocumentDraft, DocumentTemplate
from app.utils.errors import NotFoundError


def list_document_drafts(db: Session, *, user_id: str | None = None) -> list[DocumentDraft]:
    stmt = select(DocumentDraft).order_by(DocumentDraft.created_at.desc())
    if user_id:
        stmt = stmt.where(DocumentDraft.user_id == user_id)
    return list(db.scalars(stmt))


def get_document_draft(db: Session, document_id: str) -> DocumentDraft | None:
    return db.get(DocumentDraft, document_id)


def require_document_draft(db: Session, document_id: str) -> DocumentDraft:
    draft = get_document_draft(db, document_id)
    if not draft:
        raise NotFoundError("Document draft not found.")
    return draft


def create_document_draft(
    db: Session,
    *,
    user_id: str,
    template_id: str,
    title: str,
    input_json: dict[str, Any],
    rendered_html: str,
    status: str = "generated",
) -> DocumentDraft:
    draft = DocumentDraft(
        user_id=user_id,
        template_id=template_id,
        title=title,
        input_json=input_json,
        rendered_html=rendered_html,
        status=status,
    )
    db.add(draft)
    db.flush()
    return draft


def build_document_input_payload(
    *,
    extracted_data: dict[str, Any] | None,
    clause_plan: list[dict[str, Any]] | None,
    download_url: str | None,
    file_path: str | None,
    assumptions: list[str] | None,
) -> dict[str, Any]:
    return {
        **(extracted_data or {}),
        "_artifact": {
            "download_url": download_url,
            "file_path": file_path,
        },
        "_workflow": {
            "assumptions": assumptions or [],
            "clause_plan": clause_plan or [],
        },
    }


def list_document_templates(db: Session) -> list[DocumentTemplate]:
    stmt = select(DocumentTemplate).where(DocumentTemplate.is_active.is_(True)).order_by(DocumentTemplate.name.asc())
    return list(db.scalars(stmt))


def get_document_template_by_slug(db: Session, slug: str) -> DocumentTemplate | None:
    stmt = select(DocumentTemplate).where(DocumentTemplate.slug == slug, DocumentTemplate.is_active.is_(True))
    return db.scalar(stmt)


def require_document_template_by_slug(db: Session, slug: str) -> DocumentTemplate:
    template = get_document_template_by_slug(db, slug)
    if not template:
        raise NotFoundError("Template not found.")
    return template
