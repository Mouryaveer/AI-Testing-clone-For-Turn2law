from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.utils.responses import error_response

router = APIRouter()


def not_implemented() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content=error_response("Consultation endpoints are not implemented in this MVP backend."),
    )


@router.post("")
async def create_consultation() -> JSONResponse:
    return not_implemented()


@router.get("")
async def list_consultations() -> JSONResponse:
    return not_implemented()


@router.patch("/{consultation_id}")
async def update_consultation(consultation_id: str) -> JSONResponse:
    return not_implemented()
