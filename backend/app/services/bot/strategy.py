"""
app/services/bot/strategy.py
Análisis técnico: RSI, SMA20/50, MACD.
Usa librería 'ta' (compatible Python 3.11) en vez de pandas-ta.
Devuelve señal BUY / SELL / HOLD y score normalizado [-1, 1].
"""
from dataclasses import dataclass
from typing import Literal, Optional

import pandas as pd
import ta

from app.core.logging import get_logger

logger = get_logger(__name__)

Signal = Literal["BUY", "SELL", "HOLD"]


@dataclass
class TechnicalResult:
    signal: Signal
    score: float  # -1.0 (muy bajista) a 1.0 (muy alcista)
    rsi: Optional[float]
    sma20: Optional[float]
    sma50: Optional[float]
    macd_hist: Optional[float]
    reasoning: str


def analyze(df: pd.DataFrame) -> TechnicalResult:
    """
    Calcula indicadores técnicos y combina en una señal.
    df: DataFrame OHLCV de yfinance (columnas: Open, High, Low, Close, Volume)
    """
    if df is None or len(df) < 50:
        return TechnicalResult(
            signal="HOLD", score=0.0,
            rsi=None, sma20=None, sma50=None, macd_hist=None,
            reasoning="Insufficient historical data for technical analysis",
        )

    close = df["Close"].squeeze()

    # --- Indicadores con librería 'ta' ---
    try:
        rsi_val  = ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]
        sma20_val = ta.trend.SMAIndicator(close, window=20).sma_indicator().iloc[-1]
        sma50_val = ta.trend.SMAIndicator(close, window=50).sma_indicator().iloc[-1]
        macd_obj  = ta.trend.MACD(close, window_fast=12, window_slow=26, window_sign=9)
        macd_hist = macd_obj.macd_diff().iloc[-1]

        rsi       = float(rsi_val)   if pd.notna(rsi_val)   else None
        sma20     = float(sma20_val) if pd.notna(sma20_val) else None
        sma50     = float(sma50_val) if pd.notna(sma50_val) else None
        macd_h    = float(macd_hist) if pd.notna(macd_hist) else None
    except Exception as exc:
        logger.error("Technical indicator calculation failed: %s", exc)
        return TechnicalResult(
            signal="HOLD", score=0.0,
            rsi=None, sma20=None, sma50=None, macd_hist=None,
            reasoning="Indicator calculation error",
        )

    # --- Puntuación por señal ---
    votes = 0.0
    reasons = []

    # RSI: sobrevendido < 30 → compra, sobrecomprado > 70 → venta
    if rsi is not None:
        if rsi < 30:
            votes += 1.0
            reasons.append(f"RSI {rsi:.1f} oversold")
        elif rsi < 45:
            votes += 0.4
            reasons.append(f"RSI {rsi:.1f} leaning bullish")
        elif rsi > 70:
            votes -= 1.0
            reasons.append(f"RSI {rsi:.1f} overbought")
        elif rsi > 55:
            votes -= 0.4
            reasons.append(f"RSI {rsi:.1f} leaning bearish")

    # SMA20 vs SMA50: golden/death cross
    if sma20 and sma50:
        current_price = float(close.iloc[-1])
        if sma20 > sma50:
            votes += 0.5
            reasons.append("SMA20 above SMA50 (bullish)")
        else:
            votes -= 0.5
            reasons.append("SMA20 below SMA50 (bearish)")
        if current_price > sma20:
            votes += 0.3
        else:
            votes -= 0.3

    # MACD histogram: positivo → momentum alcista
    if macd_h is not None:
        if macd_h > 0:
            votes += 0.5
            reasons.append(f"MACD histogram positive ({macd_h:.3f})")
        else:
            votes -= 0.5
            reasons.append(f"MACD histogram negative ({macd_h:.3f})")

    # Normalizar a [-1, 1]
    max_votes = 2.8
    score = max(-1.0, min(1.0, votes / max_votes))

    # Umbral de decisión
    if score >= 0.3:
        signal: Signal = "BUY"
    elif score <= -0.3:
        signal = "SELL"
    else:
        signal = "HOLD"

    return TechnicalResult(
        signal=signal,
        score=round(score, 4),
        rsi=round(rsi, 2) if rsi else None,
        sma20=round(sma20, 4) if sma20 else None,
        sma50=round(sma50, 4) if sma50 else None,
        macd_hist=round(macd_h, 6) if macd_h else None,
        reasoning="; ".join(reasons) or "No clear signal",
    )
