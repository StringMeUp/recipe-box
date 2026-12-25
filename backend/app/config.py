from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    cors_origins: str = ""
    # Signs login tokens. No default: without it the backend refuses to start,
    # so tokens are never signed with a value anyone could know.
    jwt_secret: str = Field(min_length=1)
    # n8n sends this as X-API-Key to import recipes. No default either, so the
    # import endpoint is never open with a key anyone could know.
    ingest_api_key: str = Field(min_length=1)
    # Where the backend finds n8n (8.2). Empty: no call to n8n after a recipe is saved.
    n8n_url: str = ""
    # Sent to n8n's "Embed recipes" webhook, which checks it.
    embed_webhook_secret: str = ""
    # Sent to n8n's "Ask agent" webhook (8.4), which checks it.
    ask_webhook_secret: str = ""

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgres://"):
            return "postgresql+psycopg://" + value[len("postgres://") :]
        if value.startswith("postgresql://"):
            return "postgresql+psycopg://" + value[len("postgresql://") :]
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
