"""Application configuration managed exclusively through environment variables."""

from functools import lru_cache
from typing import List

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or optional .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="PhysioTrack")
    app_version: str = Field(default="1.0.0")
    environment: str = Field(default="production")
    default_language: str = Field(default="en")
    log_level: str = Field(default="INFO")

    # Security
    secret_key: str = Field(default="dev-insecure-change-in-production-physiotrack-key")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60)
    refresh_token_expire_days: int = Field(default=14)
    cookie_secure: bool = Field(default=False)
    cookie_samesite: str = Field(default="lax")
    cors_origins: str = Field(default="http://localhost:8080,http://localhost:5173")

    # Database
    postgres_db: str = Field(default="physiotrack")
    postgres_user: str = Field(default="physiotrack")
    postgres_password: str = Field(default="physiotrack")
    postgres_host: str = Field(default="physiotrack-db")
    postgres_port: int = Field(default=5432)
    database_url: str | None = Field(default=None)

    @computed_field
    @property
    def effective_database_url(self) -> str:
        """Return explicit DATABASE_URL or build a PostgreSQL psycopg URL."""
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @computed_field
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
