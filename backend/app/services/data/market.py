"""
app/services/data/market.py
Obtiene precios históricos y en tiempo real con yfinance.
Descarga históricos 1 vez al inicio del día.
Precio live en cada ciclo del bot.
"""
from datetime import datetime, timezone
from typing import Optional

import pandas as pd
import yfinance as yf

from app.core.logging import get_logger

logger = get_logger(__name__)


async def fetch_historical(ticker: str, period: str = "3mo") -> Optional[pd.DataFrame]:
    """
    Descarga OHLCV histórico para calcular indicadores técnicos.
    period: '1mo', '3mo', '6mo', '1y'
    """
    try:
        data = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        if data.empty:
            logger.warning("No historical data returned for %s", ticker)
            return None
        return data
    except Exception as exc:
        # Capa 1 §7 — detalle solo al log, nunca al usuario
        logger.error("Failed to fetch historical data for %s: %s", ticker, exc)
        return None


async def fetch_current_price(ticker: str) -> Optional[float]:
    """Precio live del ticker. Devuelve None si falla — el bot lo maneja."""
    try:
        info = yf.Ticker(ticker).fast_info
        price = getattr(info, "last_price", None) or getattr(info, "regularMarketPrice", None)
        if price is None:
            logger.warning("Could not get live price for %s", ticker)
        return float(price) if price else None
    except Exception as exc:
        logger.error("Live price fetch failed for %s: %s", ticker, exc)
        return None


def is_market_open() -> bool:
    """
    Comprueba si el mercado americano está abierto.
    Horario NYSE: 9:30–16:00 ET (lunes-viernes).
    Usa UTC internamente — Capa 1 §15.
    """
    import zoneinfo

    now_et = datetime.now(zoneinfo.ZoneInfo("America/New_York"))

    # Fin de semana
    if now_et.weekday() >= 5:
        return False

    market_open = now_et.replace(hour=9, minute=30, second=0, microsecond=0)
    market_close = now_et.replace(hour=16, minute=0, second=0, microsecond=0)
    return market_open <= now_et < market_close
