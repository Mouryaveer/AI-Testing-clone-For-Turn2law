from datetime import datetime

from sqlalchemy import JSON, Boolean, CheckConstraint, DateTime, Enum, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin

role_enum = Enum("guest", "user", "lawyer", "support", "ops", "admin", name="user_role")
case_status_enum = Enum("draft", "submitted", "classified", "matched", "closed", name="case_status")
consult_status_enum = Enum("pending", "scheduled", "completed", "cancelled", name="consult_status")
thread_message_role_enum = Enum("system", "user", "assistant", "tool", name="chat_message_role")
lead_status_enum = Enum("new", "assigned", "contacted", "won", "lost", name="lead_status")
lawyer_verification_enum = Enum("pending", "verified", "rejected", name="lawyer_verification_status")


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(role_enum, nullable=False, index=True, default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class UserProfile(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone_country_code: Mapped[str] = mapped_column(String(8), nullable=False, default="+91")
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False)
    city: Mapped[str | None] = mapped_column(String(120))


class LawyerProfile(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "lawyer_profiles"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    enrollment_number: Mapped[str | None] = mapped_column(String(120))
    bar_council: Mapped[str | None] = mapped_column(String(120))
    practice_areas: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    years_of_experience: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    city: Mapped[str | None] = mapped_column(String(120))
    rating_average: Mapped[float] = mapped_column(Numeric(3, 2), default=0, nullable=False)
    consultation_modes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    pricing_band: Mapped[str | None] = mapped_column(String(32))
    verification_status: Mapped[str] = mapped_column(lawyer_verification_enum, default="pending", index=True, nullable=False)


class LawyerDocument(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "lawyer_documents"

    lawyer_profile_id: Mapped[str] = mapped_column(ForeignKey("lawyer_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(String(80), nullable=False)
    object_key: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    review_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")


class AuthSession(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "auth_sessions"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    csrf_token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    session_token_hash: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    ip_address: Mapped[str | None] = mapped_column(String(64))
    user_agent: Mapped[str | None] = mapped_column(String(512))


class OAuthAccount(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "oauth_accounts"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    provider_account_id: Mapped[str] = mapped_column(String(255), nullable=False)
    provider_email: Mapped[str | None] = mapped_column(String(255))

    __table_args__ = (Index("ix_oauth_provider_account", "provider", "provider_account_id", unique=True),)


class LegalCase(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "legal_cases"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str | None] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(case_status_enum, default="draft", nullable=False, index=True)
    category: Mapped[str | None] = mapped_column(String(80), index=True)
    urgency: Mapped[str | None] = mapped_column(String(32))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict, nullable=False)


class CaseExtractedEntity(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "case_extracted_entities"

    case_id: Mapped[str] = mapped_column(ForeignKey("legal_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_value: Mapped[str] = mapped_column(String(255), nullable=False)
    confidence: Mapped[float | None] = mapped_column(Numeric(4, 3))


class LawyerMatch(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "lawyer_matches"

    case_id: Mapped[str] = mapped_column(ForeignKey("legal_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    lawyer_profile_id: Mapped[str] = mapped_column(ForeignKey("lawyer_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    score: Mapped[float] = mapped_column(Numeric(6, 3), nullable=False)
    explanation_json: Mapped[dict] = mapped_column("explanation", JSON, default=dict, nullable=False)
    is_selected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class Consultation(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "consultations"

    case_id: Mapped[str] = mapped_column(ForeignKey("legal_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    lawyer_profile_id: Mapped[str] = mapped_column(ForeignKey("lawyer_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(consult_status_enum, nullable=False, default="pending")
    scheduled_for: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    consultation_mode: Mapped[str | None] = mapped_column(String(32))
    notes: Mapped[str | None] = mapped_column(Text)


class ChatThread(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "chat_threads"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str | None] = mapped_column(String(200))
    jurisdiction: Mapped[str] = mapped_column(String(64), nullable=False, default="India")
    archived: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class ChatMessage(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "chat_messages"

    thread_id: Mapped[str] = mapped_column(ForeignKey("chat_threads.id", ondelete="CASCADE"), nullable=False, index=True)
    role: Mapped[str] = mapped_column(thread_message_role_enum, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    citations_json: Mapped[list[dict]] = mapped_column("citations", JSON, default=list, nullable=False)
    moderation_json: Mapped[dict] = mapped_column("moderation", JSON, default=dict, nullable=False)


class NavigatorRun(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "navigator_runs"

    user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    issue_text: Mapped[str] = mapped_column(Text, nullable=False)
    location_text: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="completed")
    result_json: Mapped[dict] = mapped_column("result", JSON, default=dict, nullable=False)
    confidence_score: Mapped[float | None] = mapped_column(Numeric(4, 3))


class DocumentTemplate(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "document_templates"

    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    schema_json: Mapped[dict] = mapped_column("schema", JSON, default=dict, nullable=False)
    template_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class DocumentDraft(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "document_drafts"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id: Mapped[str] = mapped_column(ForeignKey("document_templates.id", ondelete="RESTRICT"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    input_json: Mapped[dict] = mapped_column("input", JSON, default=dict, nullable=False)
    rendered_html: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")


class ContactLead(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "contact_leads"

    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str | None] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[str | None] = mapped_column(String(24))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    source_page: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(lead_status_enum, nullable=False, default="new", index=True)
    assigned_to_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))


class Conversation(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "conversations"

    case_id: Mapped[str | None] = mapped_column(ForeignKey("legal_cases.id", ondelete="SET NULL"), index=True)
    created_by_user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    participant_ids_json: Mapped[list[str]] = mapped_column("participant_ids", JSON, default=list, nullable=False)
    subject: Mapped[str | None] = mapped_column(String(200))


class ConversationMessage(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "conversation_messages"

    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    attachment_json: Mapped[dict | None] = mapped_column("attachment", JSON)
    read_by_json: Mapped[list[str]] = mapped_column("read_by", JSON, default=list, nullable=False)


class AuditLog(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "audit_logs"

    actor_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    target_table: Mapped[str | None] = mapped_column(String(120))
    target_id: Mapped[str | None] = mapped_column(String(120))
    request_id: Mapped[str | None] = mapped_column(String(120), index=True)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict, nullable=False)


class FeatureFlag(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "feature_flags"

    key: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    conditions_json: Mapped[dict] = mapped_column("conditions", JSON, default=dict, nullable=False)

    __table_args__ = (CheckConstraint("length(key) > 0", name="feature_flag_key_not_empty"),)


class LegalKnowledge(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "legal_knowledge"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    jurisdiction: Mapped[str] = mapped_column(String(64), nullable=False, default="India")
    embedding_json: Mapped[list[float] | None] = mapped_column("embedding", JSON, nullable=True)

