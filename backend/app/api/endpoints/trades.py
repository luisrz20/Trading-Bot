"""
app/api/endpoints/trades.py
Endpoints de historial de trades.
Rate limiting + paginación con límites (Capa 1 §4).
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.engine import get_db
from app.models.trade import Trade
from app.schemas.trade import TradeOut

router = APIRouter()


@router.get("/", response_model=list[TradeOut])
async def get_trades(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ticker: str | None = Query(default=None, max_length=10),
    db: AsyncSession = Depends(get_db),
) -> list[Trade]:
    """Historial de trades con paginación. Validación min/max en Query."""
    stmt = select(Trade).order_by(Trade.created_at.desc())
    if ticker:
        ticker_upper = ticker.upper()
        stmt = stmt.where(Trade.ticker == ticker_upper)
    stmt = stmt.limit(limit).offset(offset)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/stats")
async def get_trade_stats(db: AsyncSession = Depends(get_db)) -> dict:
    """Estadísticas agregadas del bot."""
    result = await db.execute(select(func.count(Trade.id)))
    total = result.scalar_one_or_none() or 0

    result_pnl = await db.execute(select(func.sum(Trade.pnl)))
    total_pnl = result_pnl.scalar_one_or_none() or 0.0

    return {
        "total_trades": total,
        "total_pnl": round(float(total_pnl), 4),
    }
