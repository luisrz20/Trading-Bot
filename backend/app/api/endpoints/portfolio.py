"""
app/api/endpoints/portfolio.py
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.engine import get_db
from app.models.portfolio import Portfolio, Position
from app.services.data.market import fetch_current_price

router = APIRouter()


@router.get("/")
async def get_portfolio(db: AsyncSession = Depends(get_db)) -> dict:
    result = await db.execute(select(Portfolio).limit(1))
    portfolio = result.scalar_one_or_none()
    if not portfolio:
        return {"cash": 0, "initial_capital": 0, "positions": [], "total_value": 0}

    pos_result = await db.execute(select(Position))
    positions = pos_result.scalars().all()

    positions_out = []
    total_market_value = 0.0
    for pos in positions:
        price = await fetch_current_price(pos.ticker) or pos.avg_buy_price
        market_val = pos.shares * price
        unrealized = market_val - (pos.shares * pos.avg_buy_price)
        unrealized_pct = (unrealized / (pos.shares * pos.avg_buy_price)) * 100
        total_market_value += market_val
        positions_out.append({
            "ticker": pos.ticker,
            "shares": round(pos.shares, 6),
            "avg_buy_price": round(pos.avg_buy_price, 4),
            "current_price": round(price, 4),
            "market_value": round(market_val, 4),
            "unrealized_pnl": round(unrealized, 4),
            "unrealized_pnl_pct": round(unrealized_pct, 2),
        })

    total_value = portfolio.cash + total_market_value
    total_pnl = total_value - portfolio.initial_capital
    return {
        "cash": round(portfolio.cash, 4),
        "initial_capital": portfolio.initial_capital,
        "positions": positions_out,
        "total_market_value": round(total_market_value, 4),
        "total_value": round(total_value, 4),
        "total_pnl": round(total_pnl, 4),
        "total_pnl_pct": round((total_pnl / portfolio.initial_capital) * 100, 2),
        "updated_at": portfolio.updated_at.isoformat(),
    }
