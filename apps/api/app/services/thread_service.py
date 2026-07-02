from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import ChatThread, User
from app.services.chat_service import canonicalize_thread_id
from app.utils.errors import NotFoundError


def get_user_or_guest(db: Session, user_id: str | None, default_guest_email: str) -> User:
    if user_id:
        user = db.get(User, user_id)
        if not user:
            raise NotFoundError("User not found.")
        return user

    guest_user = db.scalar(select(User).where(User.email == default_guest_email))
    if guest_user:
        return guest_user

    guest_user = User(email=default_guest_email, role="guest", is_active=True)
    db.add(guest_user)
    db.flush()
    return guest_user


def create_thread(
    db: Session,
    *,
    user_id: str,
    title: str | None = None,
    jurisdiction: str = "India",
    thread_id: str | None = None,
) -> ChatThread:
    thread = ChatThread(
        id=canonicalize_thread_id(thread_id) if thread_id else None,
        user_id=user_id,
        title=title,
        jurisdiction=jurisdiction,
    )
    db.add(thread)
    db.flush()
    return thread


def get_or_create_thread(
    db: Session,
    *,
    requested_thread_id: str,
    user_id: str,
    title: str | None = None,
    jurisdiction: str = "India",
) -> ChatThread:
    canonical_thread_id = canonicalize_thread_id(requested_thread_id)
    thread = db.get(ChatThread, canonical_thread_id)
    if thread:
        return thread
    return create_thread(
        db,
        user_id=user_id,
        title=title,
        jurisdiction=jurisdiction,
        thread_id=canonical_thread_id,
    )
