"""
app/api/endpoints/config.py
Panel de configuración del bot.
Inputs validados contra whitelist y min/max (Capa 1 §4).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timezone, date

from app.core.config import get_settings
from app.db.engine import get_db
from app.models.api_usage import ApiUsage
from app.schemas.config import BotConfigOut, BotConfigUpdate, BotStatusOut
from app.services.bot.engine import bot_engine

router = APIRouter()
settings = get_settings()


@router.get("/", response_model=BotConfigOut)
async def get_config() -> BotConfigOut:
    status_data = bot_engine.get_status()
    return BotConfigOut(
        initial_capital=settings.BOT_INITIAL_CAPITAL,
        tickers=settings.BOT_TICKERS,
        cycle_interval_minutes=settings.BOT_CYCLE_INTERVAL_MINUTES,
        news_cache_ttl_minutes=settings.NEWS_CACHE_TTL_MINUTES,
        bot_running=status_data["running"],
        market_open=status_data["market_open"],
    )


@router.get("/status", response_model=BotStatusOut)
async def get_status(db: AsyncSession = Depends(get_db)) -> BotStatusOut:
    status_data = bot_engine.get_status()
    today = date.today()

    async def _get_count(service: str) -> int:
        result = await db.execute(
            select(ApiUsage).where(
                ApiUsage.service == service,
                ApiUsage.call_date == today,
            )
        )
        rec = result.scalar_one_or_none()
        return rec.call_count if rec else 0

    return BotStatusOut(
        running=status_data["running"],
        market_open=status_data["market_open"],
        last_cycle_at=status_data["last_cycle_at"],
        next_cycle_at=status_data["next_cycle_at"],
        cycles_today=status_data["cycles_today"],
        anthropic_calls_today=await _get_count("anthropic"),
        newsapi_calls_today=await _get_count("newsapi"),
        anthropic_daily_limit=settings.OPENAI_DAILY_CALL_LIMIT,
        newsapi_daily_limit=settings.NEWSAPI_DAILY_REQUEST_LIMIT,
    )


@router.post("/start", status_code=status.HTTP_200_OK)
async def start_bot() -> dict:
    if bot_engine.running:
        raise HTTPException(status_code=400, detail="Bot is already running")
    bot_engine.start()
    return {"message": "Bot started"}


@router.post("/stop", status_code=status.HTTP_200_OK)
async def stop_bot() -> dict:
    if not bot_engine.running:
        raise HTTPException(status_code=400, detail="Bot is not running")
    bot_engine.stop()
    return {"message": "Bot stopped"}
