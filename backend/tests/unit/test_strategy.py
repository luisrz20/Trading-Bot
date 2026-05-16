"""
tests/unit/test_strategy.py
Tests del motor de análisis técnico.
Patrón Arrange / Act / Assert — Módulo M.
"""
import pandas as pd
import numpy as np
import pytest

from app.services.bot.strategy import analyze, TechnicalResult


def _make_df(n: int = 100, trend: str = "up") -> pd.DataFrame:
    """Crea un DataFrame OHLCV sintético para tests."""
    np.random.seed(42)
    if trend == "up":
        prices = np.linspace(100, 150, n) + np.random.randn(n) * 2
    elif trend == "down":
        prices = np.linspace(150, 100, n) + np.random.randn(n) * 2
    else:
        prices = np.full(n, 120.0) + np.random.randn(n) * 1

    df = pd.DataFrame({
        "Open":   prices * 0.99,
        "High":   prices * 1.02,
        "Low":    prices * 0.98,
        "Close":  prices,
        "Volume": np.random.randint(1_000_000, 5_000_000, n),
    })
    return df


class TestAnalyze:
    def test_returns_technical_result(self) -> None:
        # Arrange
        df = _make_df()
        # Act
        result = analyze(df)
        # Assert
        assert isinstance(result, TechnicalResult)

    def test_signal_is_valid(self) -> None:
        df = _make_df()
        result = analyze(df)
        assert result.signal in ("BUY", "SELL", "HOLD")

    def test_score_in_range(self) -> None:
        df = _make_df()
        result = analyze(df)
        assert -1.0 <= result.score <= 1.0

    def test_insufficient_data_returns_hold(self) -> None:
        # Arrange — menos de 50 filas
        df = _make_df(n=10)
        # Act
        result = analyze(df)
        # Assert
        assert result.signal == "HOLD"
        assert result.score == 0.0

    def test_none_data_returns_hold(self) -> None:
        result = analyze(None)  # type: ignore[arg-type]
        assert result.signal == "HOLD"

    def test_uptrend_tends_to_buy(self) -> None:
        df = _make_df(n=120, trend="up")
        result = analyze(df)
        # No es determinista, pero un uptrend fuerte tiende a BUY o score > 0
        assert result.score > -0.5

    def test_reasoning_is_string(self) -> None:
        df = _make_df()
        result = analyze(df)
        assert isinstance(result.reasoning, str)
        assert len(result.reasoning) > 0


class TestCombineSignals:
    def test_buy_combined(self) -> None:
        from app.services.bot.executor import combine_signals
        from app.services.bot.strategy import TechnicalResult

        tech = TechnicalResult(
            signal="BUY", score=0.8,
            rsi=28.0, sma20=105.0, sma50=100.0, macd_hist=0.5,
            reasoning="RSI oversold"
        )
        signal, score, reasoning = combine_signals(tech, news_score=0.6)
        assert signal == "BUY"
        assert score > 0

    def test_sell_combined(self) -> None:
        from app.services.bot.executor import combine_signals
        from app.services.bot.strategy import TechnicalResult

        tech = TechnicalResult(
            signal="SELL", score=-0.8,
            rsi=75.0, sma20=95.0, sma50=100.0, macd_hist=-0.5,
            reasoning="RSI overbought"
        )
        signal, score, reasoning = combine_signals(tech, news_score=-0.5)
        assert signal == "SELL"
        assert score < 0

    def test_conflicting_signals_hold(self) -> None:
        from app.services.bot.executor import combine_signals
        from app.services.bot.strategy import TechnicalResult

        tech = TechnicalResult(
            signal="BUY", score=0.3,
            rsi=35.0, sma20=101.0, sma50=100.0, macd_hist=0.1,
            reasoning="Mild bullish"
        )
        # Señal técnica leve alcista + noticias muy negativas → HOLD
        signal, score, _ = combine_signals(tech, news_score=-0.5)
        # Score combinado: 0.3*0.6 + (-0.5)*0.4 = 0.18 - 0.20 = -0.02 → HOLD
        assert signal == "HOLD"
