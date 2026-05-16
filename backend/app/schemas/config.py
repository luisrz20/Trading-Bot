"""
app/schemas/config.py
Schema de configuración del bot — inputs validados server-side.
Tickers contra whitelist, capital con min/max — Capa 1 §4.
"""
from typing import List, Literal

from pydantic import BaseModel, Field, field_validator

TICKER_WHITELIST = {"AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "NFLX"}


class BotConfigUpdate(BaseModel):
    initial_capital: float = Field(
        default=100_000.0,
        gt=0,
        le=10_000_000,
        description="Capital inicial ficticio en USD",
    )
    tickers: List[str] = Field(
        default=["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"],
        min_length=1,
        max_length=8,
    )
    cycle_interval_minutes: int = Field(default=30, ge=5, le=60)
    news_cache_ttl_minutes: int = Field(default=55, ge=10, le=120)

    @field_validator("tickers")
    @classmethod
    def validate_tickers(cls, v: List[str]) -> List[str]:
        """Whitelist — nunca texto libre contra la DB. Capa 1 §4."""
        cleaned = [t.strip().upper() for t in v]
        invalid = set(cleaned) - TICKER_WHITELIST
        if invalid:
            raise ValueError(f"Tickers no permitidos: {invalid}. Permitidos: {TICKER_WHITELIST}")
        return cleaned


class BotConfigOut(BaseModel):
    initial_capital: float
    tickers: List[str]
    cycle_interval_minutes: int
    news_cache_ttl_minutes: int
    bot_running: bool
    market_open: bool


class BotStatusOut(BaseModel):
    running: bool
    market_open: bool
    last_cycle_at: str | None
    next_cycle_at: str | None
    cycles_today: int
    anthropic_calls_today: int
    newsapi_calls_today: int
    anthropic_daily_limit: int
    newsapi_daily_limit: int
