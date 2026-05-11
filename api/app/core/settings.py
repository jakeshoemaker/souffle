from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = "souffle-api"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: Literal["development", "staging", "production"] = "development"

    # API
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # AI/LLM Provider
    openrouter_api_key: SecretStr | None = Field(default=None)
    default_model: str = "openrouter:anthropic/claude-haiku-4-5"

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://souffle:souffle_dev@localhost:5432/souffle"
    )
    database_test_url: str = Field(
        default="postgresql+asyncpg://souffle:souffle_dev@localhost:5432/souffle_test"
    )
    database_echo: bool = False

    # Logging
    log_level: str = "INFO"
    log_json: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
