"""
tests/integration/test_endpoints.py
Smoke tests de endpoints — Fase 3.
Verifica que la API responde correctamente en los casos principales.
Patrón Arrange / Act / Assert — Módulo M.
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch

from app.main import app
from app.db.engine import init_db, engine, Base


@pytest.fixture(autouse=True)
async def setup_db():
    """Crea tablas en DB de test antes de cada test."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as c:
        yield c


class TestHealth:
    async def test_health_returns_ok(self, client: AsyncClient):
        # Act
        response = await client.get("/health")
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "database" in data
        assert "bot_running" in data


class TestPortfolio:
    async def test_portfolio_returns_data(self, client: AsyncClient):
        response = await client.get("/api/portfolio/")
        assert response.status_code == 200
        data = response.json()
        assert "cash" in data
        assert "positions" in data
        assert "total_value" in data

    async def test_portfolio_initial_cash(self, client: AsyncClient):
        response = await client.get("/api/portfolio/")
        assert response.status_code == 200
        data = response.json()
        # Portfolio inicializado con capital del .env (default 100k)
        assert data["cash"] >= 0


class TestTrades:
    async def test_trades_returns_list(self, client: AsyncClient):
        response = await client.get("/api/trades/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    async def test_trades_limit_validation(self, client: AsyncClient):
        """Capa 1 §4 — parámetro limit con min/max."""
        # limit=0 debe ser rechazado (ge=1)
        response = await client.get("/api/trades/?limit=0")
        assert response.status_code == 422

    async def test_trades_limit_too_large(self, client: AsyncClient):
        # limit=999 debe ser rechazado (le=200)
        response = await client.get("/api/trades/?limit=999")
        assert response.status_code == 422

    async def test_trades_stats(self, client: AsyncClient):
        response = await client.get("/api/trades/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_trades" in data
        assert "total_pnl" in data


class TestConfig:
    async def test_config_returns_data(self, client: AsyncClient):
        response = await client.get("/api/config/")
        assert response.status_code == 200
        data = response.json()
        assert "tickers" in data
        assert "bot_running" in data

    async def test_status_returns_data(self, client: AsyncClient):
        response = await client.get("/api/config/status")
        assert response.status_code == 200
        data = response.json()
        assert "running" in data
        assert "market_open" in data
        assert "anthropic_calls_today" in data

    async def test_start_stop_bot(self, client: AsyncClient):
        # Stop primero (puede que esté corriendo)
        await client.post("/api/config/stop")
        # Start
        response = await client.post("/api/config/start")
        assert response.status_code == 200
        # Stop
        response = await client.post("/api/config/stop")
        assert response.status_code == 200


class TestSecurityHeaders:
    """Auditoría Fase 2 — verifica headers de seguridad en cada respuesta."""

    async def test_x_content_type_options(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.headers.get("x-content-type-options") == "nosniff"

    async def test_x_frame_options(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.headers.get("x-frame-options") == "DENY"

    async def test_referrer_policy(self, client: AsyncClient):
        response = await client.get("/health")
        assert "referrer-policy" in response.headers

    async def test_permissions_policy(self, client: AsyncClient):
        response = await client.get("/health")
        assert "permissions-policy" in response.headers

    async def test_csp_header(self, client: AsyncClient):
        response = await client.get("/health")
        assert "content-security-policy" in response.headers


class TestInputValidation:
    """Capa 1 §4 — inputs maliciosos deben ser rechazados."""

    async def test_sql_injection_in_ticker_param(self, client: AsyncClient):
        """Ticker con SQL injection debe ser ignorado o rechazado."""
        response = await client.get("/api/trades/?ticker='; DROP TABLE trades; --")
        # No debe dar 500 — o rechaza o ignora el ticker
        assert response.status_code in (200, 422)

    async def test_oversized_limit(self, client: AsyncClient):
        response = await client.get("/api/trades/?limit=99999")
        assert response.status_code == 422

    async def test_negative_offset(self, client: AsyncClient):
        response = await client.get("/api/trades/?offset=-1")
        assert response.status_code == 422
