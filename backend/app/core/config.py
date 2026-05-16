"""
app/core/config.py
Configuración central. Usa Pydantic BaseSettings.
La app NO arranca si falta un secret — Capa 1 §1 + Módulo A.
"""
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    # --- Secrets (sin default — falla si no existe) ---
    OPENAI_API_KEY: str
    NEWSAPI_KEY: str
    SECRET_KEY: str

    # --- App ---
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    DATABASE_URL: str = "sqlite+aiosqlite:///./trading_bot.db"

    # --- JWT (Módulo A) ---
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # --- Límites de gasto LLM (Módulo L) ---
    OPENAI_DAILY_CALL_LIMIT: int = 50
    NEWSAPI_DAILY_REQUEST_LIMIT: int = 80

    # --- Bot (config predeterminada free tier) ---
    BOT_INITIAL_CAPITAL: float = Field(default=100_000.0, gt=0, le=10_000_000)
    BOT_TICKERS_RAW: str = Field(default="AAPL,MSFT,GOOGL,AMZN,NVDA", alias="BOT_TICKERS")
    BOT_CYCLE_INTERVAL_MINUTES: int = Field(default=30, ge=5, le=60)
    NEWS_CACHE_TTL_MINUTES: int = Field(default=55, ge=10, le=120)

    # --- CORS ---
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = {"development", "production", "test"}
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}")
        return v

    @property
    def BOT_TICKERS(self) -> List[str]:  # noqa: N802
        allowed = {"AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "NFLX"}
        tickers = [t.strip().upper() for t in self.BOT_TICKERS_RAW.split(",") if t.strip()]
        for t in tickers:
            if t not in allowed:
                raise ValueError(f"Ticker {t!r} not in whitelist {allowed}")
        return tickers

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
