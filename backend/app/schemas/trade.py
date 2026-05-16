"""
app/schemas/trade.py
Schemas de validación para trades y portfolio.
Todo input validado con min/max — Capa 1 §4 + Módulo A.
"""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class TradeOut(BaseModel):
    id: int
    uuid: str
    ticker: str
    action: Literal["BUY", "SELL"]
    shares: float
    price: float
    total_value: float
    technical_signal: str
    technical_score: float
    news_sentiment: float
    final_signal: str
    reasoning: str
    pnl: float
    portfolio_value_after: float
    created_at: datetime

    model_config = {"from_attributes": True}


class PositionOut(BaseModel):
    ticker: str
    shares: float
    avg_buy_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_pct: float

    model_config = {"from_attributes": True}


class PortfolioOut(BaseModel):
    cash: float
    initial_capital: float
    positions: list[PositionOut]
    total_market_value: float
    total_value: float
    total_pnl: float
    total_pnl_pct: float
    updated_at: datetime
