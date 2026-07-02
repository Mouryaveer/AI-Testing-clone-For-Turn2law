from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.utils.responses import error_response

router = APIRouter(prefix="/conversations")


def not_implemented() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content=error_response("Conversation endpoints are not implemented in this MVP backend."),
    )


@router.get("")
async def list_conversations() -> JSONResponse:
    return not_implemented()


@router.post("")
async def create_conversation() -> JSONResponse:
    return not_implemented()


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str) -> JSONResponse:
    return not_implemented()


@router.post("/{conversation_id}/messages")
async def create_conversation_message(conversation_id: str) -> JSONResponse:
    return not_implemented()


@router.post("/{conversation_id}/read")
async def mark_conversation_read(conversation_id: str) -> JSONResponse:
    return not_implemented()
