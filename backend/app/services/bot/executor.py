"""
app/services/bot/executor.py
Combina señal técnica + sentimiento noticias → decisión final.
Ejecuta trade simulado y actualiza portfolio.
"""
from datetime import datetime, timezone
from typing import Literal, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.logging import get_logger
from app.models.portfolio import Portfolio, Position
from app.models.trade import Trade
from app.services.bot.strategy import TechnicalResult

logger = get_logger(__name__)

Signal = Literal["BUY", "SELL", "HOLD"]

# Pesos de la señal combinada
TECHNICAL_WEIGHT = 0.6
NEWS_WEIGHT = 0.4

# Tamaño máximo de posición por ticker (% del portfolio)
MAX_POSITION_PCT = 0.20  # 20%
# Tamaño de orden (% del cash disponible en BUY)
ORDER_SIZE_PCT = 0.10    # 10%


def combine_signals(
    technical: TechnicalResult,
    news_score: float,
) -> tuple[Signal, float, str]:
    """
    Combina señal técnica (60%) y sentimiento noticias (40%).
    Devuelve (señal, score_combinado, razonamiento).
    """
    tech_score = technical.score  # ya normalizado -1 a 1
    combined = (tech_score * TECHNICAL_WEIGHT) + (news_score * NEWS_WEIGHT)
    combined = round(max(-1.0, min(1.0, combined)), 4)

    if combined >= 0.25:
        signal: Signal = "BUY"
    elif combined <= -0.25:
        signal = "SELL"
    else:
        signal = "HOLD"

    reasoning = (
        f"Technical ({int(TECHNICAL_WEIGHT*100)}%): {technical.signal} "
        f"[{technical.reasoning[:80]}]. "
        f"News ({int(NEWS_WEIGHT*100)}%): score {news_score:+.2f}. "
        f"Combined score: {combined:+.3f} → {signal}"
    )
    return signal, combined, reasoning[:490]


async def execute_trade(
    db: AsyncSession,
    ticker: str,
    current_price: float,
    technical: TechnicalResult,
    news_score: float,
    news_reasoning: str,
) -> Optional[Trade]:
    """
    Ejecuta un trade simulado si la señal combinada es BUY o SELL.
    Devuelve el Trade creado o None si es HOLD.
    """
    signal, combined_score, reasoning = combine_signals(technical, news_score)

    if signal == "HOLD":
        logger.info("%s: HOLD (combined score %+.3f)", ticker, combined_score)
        return None

    # Obtener portfolio
    result = await db.execute(select(Portfolio).limit(1))
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        logger.error("Portfolio not initialized")
        return None

    position_result = await db.execute(
        select(Position).where(Position.ticker == ticker)
    )
    position = position_result.scalar_one_or_none()

    shares = 0.0
    pnl = 0.0

    if signal == "BUY":
        # No invertir más del MAX_POSITION_PCT del portfolio total
        total_value = portfolio.cash + await _calc_positions_value(db, current_price, ticker)
        max_invest = total_value * MAX_POSITION_PCT
        current_position_value = (position.shares * current_price) if position else 0.0

        if current_position_value >= max_invest:
            logger.info("%s: BUY skipped — max position size reached", ticker)
            return None

        invest_amount = min(portfolio.cash * ORDER_SIZE_PCT, max_invest - current_position_value)
        if invest_amount < 1.0:
            logger.info("%s: BUY skipped — insufficient cash", ticker)
            return None

        shares = invest_amount / current_price
        portfolio.cash -= invest_amount

        if position:
            # Precio medio ponderado
            total_shares = position.shares + shares
            position.avg_buy_price = (
                (position.shares * position.avg_buy_price) + (shares * current_price)
            ) / total_shares
            position.shares = total_shares
            position.updated_at = datetime.now(timezone.utc)
        else:
            position = Position(
                ticker=ticker,
                shares=shares,
                avg_buy_price=current_price,
            )
            db.add(position)

    elif signal == "SELL":
        if not position or position.shares < 0.01:
            logger.info("%s: SELL skipped — no position to sell", ticker)
            return None

        shares = position.shares  # vender todo
        sale_value = shares * current_price
        pnl = sale_value - (shares * position.avg_buy_price)
        portfolio.cash += sale_value

        await db.delete(position)

    portfolio.updated_at = datetime.now(timezone.utc)

    total_portfolio_value = portfolio.cash
    # Simplified: solo cash para el valor post-trade
    trade = Trade(
        ticker=ticker,
        action=signal,
        shares=round(shares, 6),
        price=current_price,
        total_value=round(shares * current_price, 4),
        technical_signal=technical.signal,
        technical_score=technical.score,
        news_sentiment=news_score,
        final_signal=signal,
        reasoning=f"{reasoning} | News: {news_reasoning[:80]}",
        pnl=round(pnl, 4),
        portfolio_value_after=round(portfolio.cash, 4),
    )
    db.add(trade)
    await db.flush()

    logger.info(
        "%s: %s %.4f shares @ $%.2f | PnL: $%.2f",
        ticker, signal, shares, current_price, pnl,
    )
    return trade


async def _calc_positions_value(
    db: AsyncSession, current_price: float, ticker: str
) -> float:
    """Valor aproximado de posiciones abiertas (simplificado)."""
    result = await db.execute(select(Position))
    positions = result.scalars().all()
    # En producción real consultaríamos precios de todos los tickers
    return sum(p.shares * current_price for p in positions if p.ticker == ticker)
