from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.utils.responses import error_response

router = APIRouter()


def not_implemented() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content=error_response("Authentication endpoints are not implemented in this MVP backend."),
    )


@router.post("/signup")
async def signup() -> JSONResponse:
    return not_implemented()


@router.post("/login")
async def login() -> JSONResponse:
    return not_implemented()


@router.post("/logout")
async def logout() -> JSONResponse:
    return not_implemented()


@router.post("/google")
async def google_auth() -> JSONResponse:
    return not_implemented()


@router.post("/magic-link/request")
async def request_magic_link() -> JSONResponse:
    return not_implemented()


@router.post("/magic-link/verify")
async def verify_magic_link() -> JSONResponse:
    return not_implemented()


@router.post("/reset-password/request")
async def request_password_reset() -> JSONResponse:
    return not_implemented()


@router.post("/reset-password/confirm")
async def confirm_password_reset() -> JSONResponse:
    return not_implemented()


@router.get("/me")
async def get_me() -> JSONResponse:
    return not_implemented()
