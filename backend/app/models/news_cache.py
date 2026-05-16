"""
app/models/news_cache.py
Caché de noticias + sentimiento Claude.
TTL 55 min — mantiene uso de NewsAPI y Claude dentro del free tier.
"""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.engine import Base


class NewsCache(Base):
    __tablename__ = "news_cache"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    headlines: Mapped[str] = mapped_column(Text, nullable=False)  # JSON array
    sentiment_score: Mapped[float] = mapped_column(Float, nullable=False)  # -1.0 a 1.0
    sentiment_reasoning: Mapped[str] = mapped_column(String(300), nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc),
    )
