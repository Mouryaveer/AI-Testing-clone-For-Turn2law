from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.utils.responses import error_response

router = APIRouter(prefix="/me")


def not_implemented() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content=error_response("Lawyer dashboard endpoints are not implemented in this MVP backend."),
    )


@router.get("/profile")
async def get_profile() -> JSONResponse:
    return not_implemented()


@router.patch("/profile")
async def update_profile() -> JSONResponse:
    return not_implemented()


@router.post("/documents")
async def upload_document() -> JSONResponse:
    return not_implemented()


@router.get("/leads")
async def get_leads() -> JSONResponse:
    return not_implemented()


@router.post("/availability")
async def set_availability() -> JSONResponse:
    return not_implemented()


@router.get("/analytics")
async def get_analytics() -> JSONResponse:
    return not_implemented()
