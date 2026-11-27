from __future__ import annotations

import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment and .env."""
    
    # Server
    PORT: int = 4000
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # LLM Settings
    GEMINI_API_KEY: str | None = None
    OPENAI_API_KEY: str | None = None
    PRIMARY_MODEL: str = "gemini-2.0-flash"
    FALLBACK_MODEL: str = "gemini-1.5-flash"
    
    # Cache & Extraction limits
    CACHE_TTL_SECONDS: int = 3600
    MAX_CONTENT_LENGTH_BYTES: int = 2 * 1024 * 1024  # 2MB
    REQUEST_TIMEOUT_SECONDS: float = 10.0
    MAX_REDIRECT_HOPS: int = 3
    MAX_EXTRA_PAGES: int = 2
    TOKEN_BUDGET: int = 7000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
