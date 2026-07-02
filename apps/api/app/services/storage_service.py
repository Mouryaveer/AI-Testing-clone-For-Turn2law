from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from app.core.config import settings


def ensure_files_dir() -> Path:
    directory = settings.resolved_files_dir
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def persist_pdf_bytes(pdf_bytes: bytes, *, prefix: str) -> tuple[str, str]:
    files_dir = ensure_files_dir()
    filename = f"{prefix}-{uuid4().hex}.pdf"
    file_path = files_dir / filename
    file_path.write_bytes(pdf_bytes)
    return str(file_path), f"{settings.files_url_prefix}/{filename}"
