from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.chat import MessageCreate, ThreadCreate
from app.services.chat_flow_service import process_chat_message
from app.services.chat_service import list_thread_messages, list_threads, require_thread
from app.services.thread_service import create_thread, get_user_or_guest
from app.core.config import settings
from app.utils.responses import success_response

router = APIRouter(prefix="/threads")


@router.post("")
async def create_thread_route(payload: ThreadCreate, db: Session = Depends(get_db)) -> dict:
    actor = get_user_or_guest(db, payload.user_id, settings.default_guest_email)
    thread = create_thread(
        db,
        user_id=actor.id,
        title=payload.title,
        jurisdiction=payload.jurisdiction,
    )
    db.commit()
    return success_response(
        {
            "id": thread.id,
            "title": thread.title,
            "jurisdiction": thread.jurisdiction,
            "user_id": thread.user_id,
            "created_at": thread.created_at,
        }
    )


@router.get("")
async def list_threads_route(user_id: str | None = None, db: Session = Depends(get_db)) -> dict:
    items = list_threads(db, user_id=user_id)
    return success_response(
        {
            "items": [
                {
                    "id": item.id,
                    "title": item.title,
                    "jurisdiction": item.jurisdiction,
                    "user_id": item.user_id,
                    "created_at": item.created_at,
                }
                for item in items
            ]
        }
    )


@router.get("/{thread_id}")
async def get_thread_route(thread_id: str, db: Session = Depends(get_db)) -> dict:
    thread = require_thread(db, thread_id)
    messages = list_thread_messages(db, thread.id)
    return success_response(
        {
            "id": thread.id,
            "title": thread.title,
            "jurisdiction": thread.jurisdiction,
            "user_id": thread.user_id,
            "created_at": thread.created_at,
            "messages": [
                {
                    "id": message.id,
                    "thread_id": message.thread_id,
                    "role": message.role,
                    "content": message.content,
                    "created_at": message.created_at,
                }
                for message in messages
            ],
        }
    )


@router.post("/{thread_id}/messages")
async def create_message_route(
    thread_id: str,
    payload: MessageCreate,
    db: Session = Depends(get_db),
) -> dict:
    return process_chat_message(
        db,
        requested_thread_id=thread_id,
        content=payload.content,
        user_id=payload.user_id,
    )
