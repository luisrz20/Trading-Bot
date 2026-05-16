"""
tests/unit/test_schemas.py
Tests de validación de inputs — Capa 1 §4.
Verifica que inputs maliciosos son rechazados por Pydantic.
"""
import pytest
from pydantic import ValidationError

from app.schemas.config import BotConfigUpdate


class TestBotConfigUpdate:
    def test_valid_config(self) -> None:
        config = BotConfigUpdate(
            initial_capital=50_000.0,
            tickers=["AAPL", "MSFT"],
            cycle_interval_minutes=30,
        )
        assert config.initial_capital == 50_000.0

    def test_negative_capital_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(initial_capital=-1000.0)

    def test_zero_capital_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(initial_capital=0)

    def test_capital_too_large_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(initial_capital=999_999_999.0)

    def test_ticker_not_in_whitelist_rejected(self) -> None:
        """Capa 1 §4 — enum/whitelist validation."""
        with pytest.raises(ValidationError):
            BotConfigUpdate(tickers=["FAKECORP", "SCAM"])

    def test_sql_injection_in_ticker_rejected(self) -> None:
        """Ticker con SQL injection debe ser rechazado por whitelist."""
        with pytest.raises(ValidationError):
            BotConfigUpdate(tickers=["'; DROP TABLE trades; --"])

    def test_empty_tickers_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(tickers=[])

    def test_too_many_tickers_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(tickers=["AAPL"] * 9)  # max es 8

    def test_interval_too_small_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(cycle_interval_minutes=1)  # min es 5

    def test_interval_too_large_rejected(self) -> None:
        with pytest.raises(ValidationError):
            BotConfigUpdate(cycle_interval_minutes=999)

    def test_tickers_normalized_to_uppercase(self) -> None:
        config = BotConfigUpdate(tickers=["aapl", "msft"])
        assert config.tickers == ["AAPL", "MSFT"]
