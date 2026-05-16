"""
app/services/bot/engine.py
Motor del bot de trading.
- APScheduler: ciclo técnico cada 30 min
- Solo opera en horario NYSE (9:30–16:00 ET)
- Noticias/Claude: 1 vez/hora/ticker con caché
- Broadcast de updates via WebSocket
"""
import asyncio
from datetime import datetime, timezone
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import get_settings
from app.core.logging import get_logger
from app.db.engine import AsyncSessionLocal, init_db
from app.models.portfolio import Portfolio
from app.services.ai.news_analyzer import analyze_sentiment
from app.services.bot.executor import execute_trade
from app.services.bot.strategy import analyze
from app.services.data.market import fetch_current_price, fetch_historical, is_market_open
from sqlalchemy import select

logger = get_logger(__name__)
settings = get_settings()


class TradingBotEngine:
    def __init__(self) -> None:
        self.scheduler = AsyncIOScheduler(timezone="UTC")
        self.running = False
        self.last_cycle_at: Optional[datetime] = None
        self.cycles_today: int = 0
        self._broadcast_callback = None  # WebSocket broadcast

    def set_broadcast(self, callback) -> None:  # type: ignore[type-arg]
        """Registra el callback de WebSocket para push de updates al frontend."""
        self._broadcast_callback = callback

    async def _broadcast(self, event: str, data: dict) -> None:
        if self._broadcast_callback:
            try:
                await self._broadcast_callback(event, data)
            except Exception as exc:
                logger.error("WebSocket broadcast failed: %s", exc)

    async def initialize(self) -> None:
        """Inicializa DB y portfolio si no existe."""
        await init_db()
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Portfolio).limit(1))
            portfolio = result.scalar_one_or_none()
            if not portfolio:
                portfolio = Portfolio(
                    cash=settings.BOT_INITIAL_CAPITAL,
                    initial_capital=settings.BOT_INITIAL_CAPITAL,
                )
                db.add(portfolio)
                await db.commit()
                logger.info("Portfolio initialized with $%.2f", settings.BOT_INITIAL_CAPITAL)

    async def run_cycle(self) -> None:
        """
        Un ciclo del bot:
        1. Comprueba horario de mercado
        2. Por cada ticker: datos históricos → técnico → noticias (cacheadas) → ejecuta
        3. Broadcast de estado al frontend
        """
        if not is_market_open():
            logger.info("Market closed — skipping cycle")
            return

        self.last_cycle_at = datetime.now(timezone.utc)
        self.cycles_today += 1
        logger.info("Bot cycle #%d started", self.cycles_today)

        for ticker in settings.BOT_TICKERS:
            try:
                await self._process_ticker(ticker)
            except Exception as exc:
                logger.error("Error processing %s: %s", ticker, exc)

        await self._broadcast("cycle_complete", {
            "cycles_today": self.cycles_today,
            "last_cycle_at": self.last_cycle_at.isoformat(),
        })

    async def _process_ticker(self, ticker: str) -> None:
        """Procesa un ticker completo: técnico + noticias → trade."""
        # Datos históricos
        df = await fetch_historical(ticker, period="3mo")
        current_price = await fetch_current_price(ticker)

        if df is None or current_price is None:
            logger.warning("Skipping %s — data unavailable", ticker)
            return

        # Análisis técnico
        technical = analyze(df)

        # Sentimiento noticias (cacheado 55 min)
        news_score, news_reasoning = await analyze_sentiment(ticker)

        # Ejecutar trade simulado
        async with AsyncSessionLocal() as db:
            trade = await execute_trade(
                db=db,
                ticker=ticker,
                current_price=current_price,
                technical=technical,
                news_score=news_score,
                news_reasoning=news_reasoning,
            )
            await db.commit()

        if trade:
            await self._broadcast("new_trade", {
                "ticker": ticker,
                "action": trade.action,
                "price": trade.price,
                "shares": trade.shares,
                "reasoning": trade.reasoning,
            })

    def start(self) -> None:
        """Arranca el scheduler."""
        if self.running:
            logger.warning("Bot already running")
            return

        interval = settings.BOT_CYCLE_INTERVAL_MINUTES
        self.scheduler.add_job(
            self.run_cycle,
            trigger=IntervalTrigger(minutes=interval),
            id="bot_cycle",
            replace_existing=True,
        )
        self.scheduler.start()
        self.running = True
        logger.info("Bot started — cycle every %d min", interval)

    def stop(self) -> None:
        """Detiene el scheduler."""
        if not self.running:
            return
        self.scheduler.shutdown(wait=False)
        self.running = False
        logger.info("Bot stopped")

    def get_status(self) -> dict:
        next_run = None
        job = self.scheduler.get_job("bot_cycle")
        if job and job.next_run_time:
            next_run = job.next_run_time.isoformat()

        return {
            "running": self.running,
            "market_open": is_market_open(),
            "last_cycle_at": self.last_cycle_at.isoformat() if self.last_cycle_at else None,
            "next_cycle_at": next_run,
            "cycles_today": self.cycles_today,
        }


# Instancia global — singleton
bot_engine = TradingBotEngine()
