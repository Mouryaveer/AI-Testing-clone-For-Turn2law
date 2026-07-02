from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.utils.responses import error_response

router = APIRouter()


def not_implemented() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content=error_response("Admin endpoints are not implemented in this MVP backend."),
    )


@router.get("/users")
async def list_users() -> JSONResponse:
    return not_implemented()


@router.get("/lawyers/pending")
async def pending_lawyers() -> JSONResponse:
    return not_implemented()


@router.post("/lawyers/{user_id}/verify")
async def verify_lawyer(user_id: str) -> JSONResponse:
    return not_implemented()


@router.post("/lawyers/{user_id}/reject")
async def reject_lawyer(user_id: str) -> JSONResponse:
    return not_implemented()


@router.get("/cases")
async def admin_cases() -> JSONResponse:
    return not_implemented()


@router.get("/contact-leads")
async def admin_contact_leads() -> JSONResponse:
    return not_implemented()


@router.patch("/contact-leads/{lead_id}/assign")
async def assign_contact_lead(lead_id: str) -> JSONResponse:
    return not_implemented()


@router.get("/audit-logs")
async def admin_audit_logs() -> JSONResponse:
    return not_implemented()


@router.get("/feature-flags")
async def get_feature_flags() -> JSONResponse:
    return not_implemented()


@router.patch("/feature-flags/{key}")
async def patch_feature_flag(key: str) -> JSONResponse:
    return not_implemented()
