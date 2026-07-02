from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import ChatMessage, ChatThread
from app.utils.errors import NotFoundError, ValidationError

THREAD_NAMESPACE = uuid.UUID("35d0b436-4258-4c6b-9a6a-428a1ff6a5c0")


def canonicalize_thread_id(thread_id: str) -> str:
    if not thread_id:
        raise ValidationError("Thread id is required.")
    try:
        return str(uuid.UUID(thread_id))
    except ValueError:
        return str(uuid.uuid5(THREAD_NAMESPACE, thread_id))


def get_thread(db: Session, thread_id: str) -> ChatThread | None:
    canonical_thread_id = canonicalize_thread_id(thread_id)
    return db.get(ChatThread, canonical_thread_id)


def require_thread(db: Session, thread_id: str) -> ChatThread:
    thread = get_thread(db, thread_id)
    if not thread:
        raise NotFoundError("Thread not found.")
    return thread


def list_threads(db: Session, *, user_id: str | None = None) -> list[ChatThread]:
    stmt = select(ChatThread).order_by(ChatThread.created_at.desc())
    if user_id:
        stmt = stmt.where(ChatThread.user_id == user_id)
    return list(db.scalars(stmt))


def list_thread_messages(db: Session, thread_id: str) -> list[ChatMessage]:
    canonical_thread_id = canonicalize_thread_id(thread_id)
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.thread_id == canonical_thread_id)
        .order_by(ChatMessage.created_at.asc())
    )
    return list(db.scalars(stmt))


def create_message(
    db: Session,
    *,
    thread_id: str,
    role: str,
    content: str,
    citations_json: list[dict[str, Any]] | None = None,
    moderation_json: dict[str, Any] | None = None,
) -> ChatMessage:
    message = ChatMessage(
        thread_id=canonicalize_thread_id(thread_id),
        role=role,
        content=content.strip(),
        citations_json=citations_json or [],
        moderation_json=moderation_json or {},
    )
    db.add(message)
    db.flush()
    return message


def serialize_message(message: ChatMessage) -> dict[str, str]:
    return {
        "id": message.id,
        "thread_id": message.thread_id,
        "role": message.role,
        "content": message.content,
    }


def to_langchain_messages(messages: Sequence[ChatMessage]) -> list[BaseMessage]:
    lc_messages: list[BaseMessage] = []
    for message in messages:
        if message.role == "user":
            lc_messages.append(HumanMessage(content=message.content))
        elif message.role == "assistant":
            lc_messages.append(AIMessage(content=message.content))
        else:
            lc_messages.append(SystemMessage(content=message.content))
    return lc_messages
