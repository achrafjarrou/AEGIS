from pydantic_settings import BaseSettings
from typing import List
import secrets


class Settings(BaseSettings):
    # ── Application ─────────────────────────────────────────────
    APP_NAME: str = "AEGIS"
    APP_VERSION: str = "2.0.0"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    DEBUG: bool = False

    # ── Database ────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite+aiosqlite:///./aegis.db"

    # ── OpenAI ──────────────────────────────────────────────────
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_SCORING_MODEL: str = "gpt-4o"
    OPENAI_MINI_MODEL: str = "gpt-4o-mini"

    # ── JWT ─────────────────────────────────────────────────────
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 jours
    ALGORITHM: str = "HS256"

    # ── CORS ────────────────────────────────────────────────────
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8080",
    ]

    # ── Proctoring ──────────────────────────────────────────────
    PROCTORING_ENABLED: bool = True
    AI_TEXT_DETECTION_THRESHOLD: float = 0.65
    INACTIVITY_THRESHOLD_SECONDS: int = 180

    # ── Rate Limiting ───────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
