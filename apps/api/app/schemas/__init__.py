"""Pydantic schemas package."""
from app.schemas.chat import (
    ChatAnswerReply,
    ChatDocumentReply,
    ChatErrorReply,
    ChatMessageData,
    ChatQuestionReply,
    DocumentDraftData,
    DocumentGenerateRequest,
    DocumentTemplateData,
    MessageCreate,
    ThreadCreate,
    ThreadData,
)
from app.schemas.common import ApiResponse, MetaEnvelope
from app.schemas.public import ContactLeadCreate

__all__ = [
    "ApiResponse",
    "ChatAnswerReply",
    "ChatDocumentReply",
    "ChatErrorReply",
    "ChatMessageData",
    "ChatQuestionReply",
    "ContactLeadCreate",
    "DocumentDraftData",
    "DocumentGenerateRequest",
    "DocumentTemplateData",
    "MessageCreate",
    "MetaEnvelope",
    "ThreadCreate",
    "ThreadData",
]
