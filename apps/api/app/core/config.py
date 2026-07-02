from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "apps/api/.env"),
        extra="ignore",
    )

    environment: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/nyaysetu"
    redis_url: str = "redis://localhost:6379/0"
    session_secret: str = "change-me"
    csrf_secret: str = "change-me"
    app_name: str = "NyaySetu"
    api_v1_prefix: str = "/api/v1"
    files_dir: str = "storage/files"
    files_url_prefix: str = "/files"
    default_guest_email: str = "guest@turn2law.local"
    google_ai_api_key: str | None = None
    google_ai_model_general: str = "gemini-2.5-flash"
    google_ai_model_structured: str = "gemini-2.5-flash"
    llm_timeout_seconds: int = 45
    llm_max_retries: int = 2
    use_llm: bool = False

    @property
    def resolved_files_dir(self) -> Path:
        return Path(self.files_dir).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
