from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models.core import DocumentTemplate, LawyerProfile, User
from app.services.document_service import get_document_template_by_slug, list_document_templates
from app.utils.template_catalog import get_template_definitions, resolve_template_definition


def seed_default_templates(db: Session) -> list[DocumentTemplate]:
    definitions = get_template_definitions()
    seeded: list[DocumentTemplate] = []
    for definition in definitions.values():
        template = get_document_template_by_slug(db, definition["slug"])
        if template:
            template.name = definition["name"]
            template.category = definition["category"]
            template.schema_json = definition["schema"]
            template.is_active = True
            seeded.append(template)
            continue

        template = DocumentTemplate(
            slug=definition["slug"],
            name=definition["name"],
            category=definition["category"],
            schema_json=definition["schema"],
            is_active=True,
        )
        db.add(template)
        db.flush()
        seeded.append(template)
    return seeded


def get_template_runtime_definition(db: Session, slug: str) -> dict[str, Any]:
    template = get_document_template_by_slug(db, slug)
    fallback = get_template_definitions().get(slug)
    schema = template.schema_json if template else (fallback["schema"] if fallback else {})
    return {
        "slug": slug,
        "name": template.name if template else fallback["name"],
        "category": template.category if template else fallback["category"],
        "schema": schema,
        "fields": fallback.get("fields", []),
        "body": fallback["body"],
        "aliases": fallback.get("aliases", []),
        "template_id": template.id if template else None,
    }


def resolve_runtime_template_by_document_type(db: Session, document_type: str | None) -> dict[str, Any] | None:
    definition = resolve_template_definition(document_type)
    if not definition:
        return None

    seed_default_templates(db)
    return get_template_runtime_definition(db, definition["slug"])


def list_seeded_templates(db: Session) -> list[DocumentTemplate]:
    seed_default_templates(db)
    return list_document_templates(db)


MOCK_LAWYERS: tuple[dict[str, Any], ...] = (
    {
        "email": "ananya.rao.lawyer@nyaysetu.local",
        "city": "Hyderabad",
        "practice_areas": ["employment", "commercial", "startup"],
        "years_of_experience": 9,
        "rating_average": 4.8,
        "pricing_band": "mid",
        "consultation_modes": ["video", "phone", "in_person"],
    },
    {
        "email": "vikram.mehta.lawyer@nyaysetu.local",
        "city": "Delhi",
        "practice_areas": ["property", "consumer", "civil"],
        "years_of_experience": 12,
        "rating_average": 4.7,
        "pricing_band": "premium",
        "consultation_modes": ["video", "in_person"],
    },
    {
        "email": "farah.khan.lawyer@nyaysetu.local",
        "city": "Mumbai",
        "practice_areas": ["commercial", "vendor", "partnership", "corporate"],
        "years_of_experience": 11,
        "rating_average": 4.9,
        "pricing_band": "premium",
        "consultation_modes": ["video", "phone"],
    },
    {
        "email": "arjun.reddy.lawyer@nyaysetu.local",
        "city": "Bengaluru",
        "practice_areas": ["startup", "ip", "employment", "commercial"],
        "years_of_experience": 8,
        "rating_average": 4.6,
        "pricing_band": "mid",
        "consultation_modes": ["video", "phone", "in_person"],
    },
    {
        "email": "neha.singh.lawyer@nyaysetu.local",
        "city": "Chennai",
        "practice_areas": ["family", "consumer", "property", "civil"],
        "years_of_experience": 10,
        "rating_average": 4.5,
        "pricing_band": "accessible",
        "consultation_modes": ["phone", "video"],
    },
)


def seed_mock_lawyers(db: Session) -> list[LawyerProfile]:
    seeded: list[LawyerProfile] = []
    for index, item in enumerate(MOCK_LAWYERS, start=1):
        user = db.query(User).filter(User.email == item["email"]).one_or_none()
        if not user:
            user = User(email=item["email"], role="lawyer", is_active=True)
            db.add(user)
            db.flush()

        profile = db.query(LawyerProfile).filter(LawyerProfile.user_id == user.id).one_or_none()
        if not profile:
            profile = LawyerProfile(user_id=user.id)
            db.add(profile)
            db.flush()

        profile.enrollment_number = f"MOCK/BCI/{2026}/{index:04d}"
        profile.bar_council = "Bar Council of India"
        profile.practice_areas = item["practice_areas"]
        profile.years_of_experience = item["years_of_experience"]
        profile.city = item["city"]
        profile.rating_average = item["rating_average"]
        profile.consultation_modes = item["consultation_modes"]
        profile.pricing_band = item["pricing_band"]
        profile.verification_status = "verified"
        seeded.append(profile)
    return seeded
