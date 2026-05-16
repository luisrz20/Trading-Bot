"""
app/models/trade.py
Modelo de trades simulados.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.engine import Base


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    uuid: Mapped[str] = mapped_column(
        String(36), default=lambda: str(uuid.uuid4()), unique=True, index=True
    )
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(4), nullable=False)  # BUY | SELL
    shares: Mapped[float] = mapped_column(Float, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    total_value: Mapped[float] = mapped_column(Float, nullable=False)

    # Señales que motivaron la decisión
    technical_signal: Mapped[str] = mapped_column(String(10), nullable=False)  # BUY|SELL|HOLD
    technical_score: Mapped[float] = mapped_column(Float, nullable=False)
    news_sentiment: Mapped[float] = mapped_column(Float, nullable=False)  # -1.0 a 1.0
    final_signal: Mapped[str] = mapped_column(String(10), nullable=False)

    # Por qué lo hizo — legible para el usuario
    reasoning: Mapped[str] = mapped_column(String(500), nullable=False)

    # P&L
    pnl: Mapped[float] = mapped_column(Float, default=0.0)
    portfolio_value_after: Mapped[float] = mapped_column(Float, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
    )
