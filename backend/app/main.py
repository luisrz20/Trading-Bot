"""
app/main.py
Punto de entrada de FastAPI.
- Security headers obligatorios (Capa 1 §6)
- CORS restringido (Capa 1 §6)
- Rate limiting con slowapi (Capa 1 §2)
- Health check con estado de DB
- Errores genéricos al cliente (Capa 1 §7)
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import text

from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.db.engine import AsyncSessionLocal, init_db
from app.services.bot.engine import bot_engine
from app.api.endpoints import trades, portfolio, config, ws

settings = get_settings()
setup_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting Trading Bot API — environment: %s", settings.ENVIRONMENT)
    await init_db()
    await bot_engine.initialize()
    bot_engine.set_broadcast(ws.broadcast)
    bot_engine.start()
    yield
    bot_engine.stop()
    logger.info("Trading Bot API shutdown complete")


app = FastAPI(
    title="Trading Bot API",
    version="1.0.0",
    # Ocultar docs en producción (Capa 1 §7 — no exponer info interna)
    docs_url="/docs" if not settings.is_production else None,
    redoc_url=None,
    lifespan=lifespan,
)

# ── Rate limiting ──────────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ── Security headers middleware (Capa 1 §6) ───────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next):  # type: ignore[no-untyped-def]
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "connect-src 'self' ws://localhost:* wss://localhost:*; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'"
    )
    if settings.is_production:
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
    return response


# ── CORS — solo orígenes específicos (Capa 1 §6) ──────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # NUNCA ["*"] en prod
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


# ── Routers ───────────────────────────────────────────────────────────────
app.include_router(trades.router, prefix="/api/trades", tags=["trades"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["portfolio"])
app.include_router(config.router, prefix="/api/config", tags=["config"])
app.include_router(ws.router, prefix="/ws", tags=["websocket"])


# ── Health check (Módulo M) ───────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health() -> dict:
    """Health check con verificación de DB."""
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        db_status = "disconnected"

    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "database": db_status,
        "bot_running": bot_engine.running,
        "market_open": bot_engine.get_status()["market_open"],
    }


# ── Error handlers — genérico al cliente (Capa 1 §7) ─────────────────────
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception on %s: %s", request.url.path, exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal error occurred. Please try again."},
    )
