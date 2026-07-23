"""
AI Voice Assistant — Application Settings

Uses Pydantic BaseSettings for type-safe, validated environment variable loading.
All settings are read from the .env file at startup and validated at import time.
This provides a fast-fail on misconfiguration before the server accepts requests.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, MongoDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    The @lru_cache'd get_settings() factory ensures this object is
    instantiated once and reused across the entire application lifetime,
    making it safe to use as a FastAPI dependency.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Application ─────────────────────────────────────────────────────────
    app_name: str = Field(default="AI Voice Assistant", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    environment: Literal["development", "staging", "production"] = Field(
        default="development", alias="ENVIRONMENT"
    )
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", alias="LOG_LEVEL"
    )

    # ─── Server ──────────────────────────────────────────────────────────────
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    workers: int = Field(default=1, alias="WORKERS")
    reload: bool = Field(default=False, alias="RELOAD")

    # ─── Security ────────────────────────────────────────────────────────────
    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=30, alias="REFRESH_TOKEN_EXPIRE_DAYS")

    @field_validator("jwt_secret_key")
    @classmethod
    def jwt_secret_must_be_long_enough(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters long.")
        return v

    # ─── MongoDB ─────────────────────────────────────────────────────────────
    mongodb_url: MongoDsn = Field(alias="MONGODB_URL")
    mongodb_database: str = Field(default="voice_assistant", alias="MONGODB_DATABASE")

    # ─── Redis ───────────────────────────────────────────────────────────────
    redis_url: RedisDsn = Field(alias="REDIS_URL")
    redis_max_connections: int = Field(default=10, alias="REDIS_MAX_CONNECTIONS")

    # ─── OpenAI ──────────────────────────────────────────────────────────────
    openai_api_key: str = Field(alias="OPENAI_API_KEY")
    openai_chat_model: str = Field(default="gpt-4.5-preview", alias="OPENAI_CHAT_MODEL")
    openai_whisper_model: str = Field(default="whisper-1", alias="OPENAI_WHISPER_MODEL")
    openai_tts_model: str = Field(default="tts-1-hd", alias="OPENAI_TTS_MODEL")
    openai_tts_voice: str = Field(default="alloy", alias="OPENAI_TTS_VOICE")
    openai_max_tokens: int = Field(default=2048, alias="OPENAI_MAX_TOKENS")
    openai_temperature: float = Field(default=0.7, alias="OPENAI_TEMPERATURE")

    # ─── CORS ────────────────────────────────────────────────────────────────
    cors_origins: str = Field(
        default="http://localhost:8081", alias="CORS_ORIGINS"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    # ─── Rate Limiting ───────────────────────────────────────────────────────
    rate_limit_requests: int = Field(default=100, alias="RATE_LIMIT_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")

    # ─── Computed ────────────────────────────────────────────────────────────
    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached singleton Settings instance.

    Use as a FastAPI dependency:
        from app.config.settings import get_settings
        settings = Depends(get_settings)
    """
    return Settings()  # type: ignore[call-arg]


# Module-level settings instance for non-DI usage (e.g., logging setup at import time).
settings: Settings = get_settings()
