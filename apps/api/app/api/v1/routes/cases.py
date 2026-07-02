from __future__ import annotations

import re
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.models.core import LegalCase, LawyerMatch, LawyerProfile, User
from app.services.template_service import seed_mock_lawyers
from app.utils.responses import success_response

router = APIRouter()

DEMO_USER_EMAIL = "demo.user@nyaysetu.local"

CATEGORY_KEYWORDS: dict[str, set[str]] = {
    "employment": {"salary", "employee", "employer", "termination", "notice", "job", "wages", "workplace"},
    "property": {"rent", "tenant", "landlord", "lease", "deposit", "property", "eviction"},
    "consumer": {"refund", "defect", "consumer", "service", "ecommerce", "warranty", "complaint"},
    "commercial": {"contract", "payment", "invoice", "breach", "vendor", "supplier", "business"},
    "startup": {"founder", "equity", "startup", "shares", "investment", "esop", "ip"},
    "family": {"marriage", "divorce", "maintenance", "custody", "domestic"},
}


class CaseCreateRequest(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    description: str = Field(min_length=1)
    city: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=80)
    urgency: str | None = Field(default="normal", max_length=32)


class CaseUpdateRequest(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, min_length=1)
    city: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=80)
    urgency: str | None = Field(default=None, max_length=32)
    status: str | None = Field(default=None, max_length=32)


def _get_demo_user(db: Session) -> User:
    user = db.query(User).filter(User.email == DEMO_USER_EMAIL).one_or_none()
    if user:
        return user
    user = User(email=DEMO_USER_EMAIL, role="user", is_active=True)
    db.add(user)
    db.flush()
    return user


def _classify_case(description: str, category: str | None = None) -> str:
    if category:
        return category.lower().strip()
    words = set(re.findall(r"\b[a-z]{3,}\b", description.lower()))
    scored = [(len(words & keywords), name) for name, keywords in CATEGORY_KEYWORDS.items()]
    scored.sort(reverse=True)
    return scored[0][1] if scored and scored[0][0] else "general"


def _case_to_dict(case: LegalCase) -> dict[str, Any]:
    return {
        "id": case.id,
        "title": case.title,
        "description": case.description,
        "city": case.city,
        "status": case.status,
        "category": case.category,
        "urgency": case.urgency,
        "metadata": case.metadata_json,
        "created_at": case.created_at.isoformat() if case.created_at else None,
        "updated_at": case.updated_at.isoformat() if case.updated_at else None,
    }


def _rating(value: Any) -> float:
    if isinstance(value, Decimal):
        return float(value)
    return float(value or 0)


def _score_lawyer(case: LegalCase, lawyer: LawyerProfile) -> tuple[float, list[str]]:
    reasons: list[str] = []
    category = (case.category or "general").lower()
    practice_areas = {str(area).lower() for area in lawyer.practice_areas or []}

    score = 20.0
    if category in practice_areas:
        score += 40
        reasons.append(f"Specializes in {category} matters")
    elif practice_areas & {"commercial", "civil"}:
        score += 15
        reasons.append("Has adjacent civil/commercial experience")

    if case.city and lawyer.city and case.city.lower() == lawyer.city.lower():
        score += 20
        reasons.append(f"Local to {case.city}")
    elif lawyer.city:
        score += 8
        reasons.append(f"Available from {lawyer.city}")

    experience_bonus = min(lawyer.years_of_experience or 0, 15)
    score += experience_bonus
    if experience_bonus:
        reasons.append(f"{lawyer.years_of_experience} years of experience")

    rating = _rating(lawyer.rating_average)
    score += min(rating * 4, 20)
    if rating:
        reasons.append(f"{rating:.1f}/5 client rating")

    if "video" in (lawyer.consultation_modes or []):
        score += 5
        reasons.append("Supports video consultation")

    return round(min(score, 100), 2), reasons


def _lawyer_to_match_dict(db: Session, match: LawyerMatch, lawyer: LawyerProfile) -> dict[str, Any]:
    user = db.get(User, lawyer.user_id) if lawyer.user_id else None
    return {
        "match_id": match.id,
        "lawyer_profile_id": lawyer.id,
        "name": (user.email.split("@")[0].replace(".", " ").title() if user else "NyaySetu Lawyer"),
        "city": lawyer.city,
        "practice_areas": lawyer.practice_areas,
        "years_of_experience": lawyer.years_of_experience,
        "rating_average": _rating(lawyer.rating_average),
        "consultation_modes": lawyer.consultation_modes,
        "pricing_band": lawyer.pricing_band,
        "score": _rating(match.score),
        "reasons": match.explanation_json.get("reasons", []),
        "is_selected": match.is_selected,
    }


def _generate_matches(db: Session, case: LegalCase) -> list[dict[str, Any]]:
    seed_mock_lawyers(db)
    lawyers = db.query(LawyerProfile).filter(LawyerProfile.verification_status == "verified").all()
    ranked: list[tuple[float, list[str], LawyerProfile]] = []
    for lawyer in lawyers:
        score, reasons = _score_lawyer(case, lawyer)
        ranked.append((score, reasons, lawyer))
    ranked.sort(key=lambda item: item[0], reverse=True)

    results: list[dict[str, Any]] = []
    for score, reasons, lawyer in ranked[:5]:
        match = (
            db.query(LawyerMatch)
            .filter(LawyerMatch.case_id == case.id, LawyerMatch.lawyer_profile_id == lawyer.id)
            .one_or_none()
        )
        if not match:
            match = LawyerMatch(case_id=case.id, lawyer_profile_id=lawyer.id, score=score)
            db.add(match)
            db.flush()
        match.score = score
        match.explanation_json = {"reasons": reasons}
        results.append(_lawyer_to_match_dict(db, match, lawyer))

    case.status = "matched"
    db.flush()
    return results


@router.post("")
async def create_case(payload: CaseCreateRequest, db: Session = Depends(get_db)) -> dict:
    user = _get_demo_user(db)
    category = _classify_case(payload.description, payload.category)
    case = LegalCase(
        user_id=user.id,
        title=payload.title or payload.description[:80],
        description=payload.description,
        city=payload.city,
        category=category,
        urgency=payload.urgency,
        status="submitted",
        metadata_json={"source": "consult_page"},
    )
    db.add(case)
    db.flush()
    matches = _generate_matches(db, case)
    db.commit()
    db.refresh(case)
    return success_response({"case": _case_to_dict(case), "matches": matches})


@router.get("")
async def list_cases(db: Session = Depends(get_db)) -> dict:
    cases = db.query(LegalCase).order_by(LegalCase.created_at.desc()).all()
    return success_response({"items": [_case_to_dict(case) for case in cases]})


@router.get("/{case_id}")
async def get_case(case_id: str, db: Session = Depends(get_db)) -> dict:
    case = db.get(LegalCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return success_response(_case_to_dict(case))


@router.patch("/{case_id}")
async def update_case(case_id: str, payload: CaseUpdateRequest, db: Session = Depends(get_db)) -> dict:
    case = db.get(LegalCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        if key == "category" and value:
            value = _classify_case(case.description, value)
        setattr(case, key, value)
    if payload.description and not payload.category:
        case.category = _classify_case(payload.description)
    db.commit()
    db.refresh(case)
    return success_response(_case_to_dict(case))


@router.post("/{case_id}/classify")
async def classify_case(case_id: str, db: Session = Depends(get_db)) -> dict:
    case = db.get(LegalCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    case.category = _classify_case(case.description, case.category)
    case.status = "classified"
    db.commit()
    db.refresh(case)
    return success_response(_case_to_dict(case))


@router.get("/{case_id}/matches")
async def get_case_matches(case_id: str, db: Session = Depends(get_db)) -> dict:
    case = db.get(LegalCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    matches = _generate_matches(db, case)
    db.commit()
    return success_response({"case_id": case.id, "items": matches})


@router.post("/{case_id}/select-lawyer")
async def select_lawyer(case_id: str, lawyer_profile_id: str, db: Session = Depends(get_db)) -> dict:
    case = db.get(LegalCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    matches = db.query(LawyerMatch).filter(LawyerMatch.case_id == case.id).all()
    selected = None
    for match in matches:
        match.is_selected = match.lawyer_profile_id == lawyer_profile_id
        if match.is_selected:
            selected = match
    if not selected:
        raise HTTPException(status_code=404, detail="Lawyer match not found")
    db.commit()
    return success_response({"case_id": case.id, "lawyer_profile_id": lawyer_profile_id})
