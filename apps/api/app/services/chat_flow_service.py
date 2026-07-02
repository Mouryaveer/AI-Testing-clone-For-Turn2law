from __future__ import annotations

import logging

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger, log_event
from app.services.agent_service import execute_legal_agent
from app.services.chat_service import create_message, list_thread_messages, to_langchain_messages
from app.services.thread_service import get_or_create_thread, get_user_or_guest
from app.utils.errors import AppError

logger = get_logger(__name__)


def _persist_failure_message(db: Session, *, thread_id: str, error_text: str) -> dict:
    assistant_message = create_message(
        db,
        thread_id=thread_id,
        role="assistant",
        content=error_text,
        moderation_json={"action": "error"},
    )
    db.commit()
    return {"error": error_text}


def process_chat_message(
    db: Session,
    *,
    requested_thread_id: str,
    content: str,
    user_id: str | None = None,
) -> dict:
    if not content.strip():
        raise AppError("Message content cannot be empty.")

    try:
        actor = get_user_or_guest(db, user_id, settings.default_guest_email)
        thread = get_or_create_thread(
            db,
            requested_thread_id=requested_thread_id,
            user_id=actor.id,
            title=content[:80],
        )
        create_message(db, thread_id=thread.id, role="user", content=content)
        db.commit()
        log_event(logger, logging.INFO, "request_received", thread_id=thread.id, user_id=actor.id)
    except SQLAlchemyError as exc:
        db.rollback()
        raise AppError("Unable to save the user message.") from exc

    try:
        persisted_messages = list_thread_messages(db, thread.id)
        agent_state = execute_legal_agent(
            db,
            thread_id=thread.id,
            user_id=actor.id,
            jurisdiction=thread.jurisdiction,
            latest_user_message=content,
            messages=to_langchain_messages(persisted_messages),
        )
        db.commit()
        response_payload = agent_state.get("response_payload")
        if not response_payload:
            raise AppError("The legal agent returned an empty response.")
        return response_payload
    except AppError:
        db.rollback()
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        log_event(logger, logging.ERROR, "db_finalize_failed", thread_id=thread.id, error=str(exc))
        return _persist_failure_message(
            db,
            thread_id=thread.id,
            error_text="AI service temporarily unavailable. Please retry.",
        )
    except Exception as exc:
        db.rollback()
        log_event(logger, logging.ERROR, "agent_execution_failed", thread_id=thread.id, error=str(exc))
        return _persist_failure_message(
            db,
            thread_id=thread.id,
            error_text="AI service temporarily unavailable. Please retry.",
        )
