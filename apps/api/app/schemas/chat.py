from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ThreadCreate(BaseModel):
    user_id: str | None = None
    title: str | None = Field(default=None, max_length=200)
    jurisdiction: str = Field(default="India", max_length=64)


class MessageCreate(BaseModel):
    role: Literal["user"] = "user"
    content: str = Field(min_length=1)
    user_id: str | None = None


class ChatMessageData(BaseModel):
    id: str
    thread_id: str
    role: str
    content: str
    created_at: datetime


class ThreadData(BaseModel):
    id: str
    title: str | None
    jurisdiction: str
    user_id: str
    created_at: datetime


class ChatAnswerReply(BaseModel):
    type: Literal["answer"]
    content: str
    disclaimer: str


class ChatQuestionReply(BaseModel):
    type: Literal["question"]
    questions: list[str] = Field(default_factory=list)


class ChatDocumentReply(BaseModel):
    message: str
    type: Literal["document"]
    download_url: str
    preview: str


class ChatErrorReply(BaseModel):
    error: str


class DocumentGenerateRequest(BaseModel):
    thread_id: str | None = None
    user_id: str | None = None
    template_slug: str = Field(min_length=1)
    input_json: dict[str, Any] = Field(default_factory=dict)


class DocumentTemplateData(BaseModel):
    id: str
    slug: str
    name: str
    category: str
    template_schema: dict[str, Any]


class DocumentDraftData(BaseModel):
    id: str
    title: str
    status: str
    template_id: str
    rendered_html: str | None
    input_json: dict[str, Any]
    created_at: datetime
