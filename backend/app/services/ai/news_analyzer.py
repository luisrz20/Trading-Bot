"""
app/services/ai/news_analyzer.py
Análisis de sentimiento de noticias con OpenAI GPT-4o mini.
- Caché TTL 55 min en DB (evita repetir llamadas)
- Límite diario de calls (Módulo L)
- System prompt separado del user input (Módulo L)
- Solo envía titulares, nunca PII (Módulo L)
"""
import json
from datetime import datetime, timedelta, timezone
from typing import Optional

import httpx
from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.logging import get_logger
from app.db.engine import AsyncSessionLocal
from app.models.api_usage import ApiUsage
from app.models.news_cache import NewsCache
from sqlalchemy import select

logger = get_logger(__name__)
settings = get_settings()

# System prompt fijo — separado del input del usuario (Módulo L)
_SYSTEM_PROMPT = (
    "You are a financial sentiment analyzer. "
    "Given a list of news headlines about a stock, return ONLY a JSON object with two keys: "
    '"score" (float from -1.0 very negative to 1.0 very positive) and '
    '"reasoning" (one sentence max 100 chars explaining the score). '
    "No markdown, no extra text, just the JSON object."
)


async def _count_calls_today(service: str) -> int:
    async with AsyncSessionLocal() as session:
        today = datetime.now(timezone.utc).date()
        result = await session.execute(
            select(ApiUsage).where(
                ApiUsage.service == service,
                ApiUsage.call_date == today,
            )
        )
        record = result.scalar_one_or_none()
        return record.call_count if record else 0


async def _increment_call_count(service: str) -> None:
    async with AsyncSessionLocal() as session:
        today = datetime.now(timezone.utc).date()
        result = await session.execute(
            select(ApiUsage).where(
                ApiUsage.service == service,
                ApiUsage.call_date == today,
            )
        )
        record = result.scalar_one_or_none()
        if record:
            record.call_count += 1
            record.last_called_at = datetime.now(timezone.utc)
        else:
            record = ApiUsage(
                service=service,
                call_date=today,
                call_count=1,
            )
            session.add(record)
        await session.commit()


async def _get_cached_sentiment(ticker: str) -> Optional[tuple[float, str]]:
    async with AsyncSessionLocal() as session:
        ttl_cutoff = datetime.now(timezone.utc) - timedelta(minutes=settings.NEWS_CACHE_TTL_MINUTES)
        result = await session.execute(
            select(NewsCache).where(
                NewsCache.ticker == ticker,
                NewsCache.fetched_at >= ttl_cutoff,
            ).order_by(NewsCache.fetched_at.desc())
        )
        cached = result.scalar_one_or_none()
        if cached:
            logger.info("Cache hit for %s sentiment", ticker)
            return cached.sentiment_score, cached.sentiment_reasoning
    return None


async def _save_to_cache(
    ticker: str, headlines: list[str], score: float, reasoning: str
) -> None:
    async with AsyncSessionLocal() as session:
        entry = NewsCache(
            ticker=ticker,
            headlines=json.dumps(headlines),
            sentiment_score=score,
            sentiment_reasoning=reasoning,
        )
        session.add(entry)
        await session.commit()


async def fetch_news_headlines(ticker: str) -> list[str]:
    calls_today = await _count_calls_today("newsapi")
    if calls_today >= settings.NEWSAPI_DAILY_REQUEST_LIMIT:
        logger.warning("NewsAPI daily limit reached (%d). Skipping.", calls_today)
        return []

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": ticker,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 5,
        "apiKey": settings.NEWSAPI_KEY,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            await _increment_call_count("newsapi")
            articles = data.get("articles", [])
            return [a["title"] for a in articles if a.get("title")]
    except Exception as exc:
        logger.error("NewsAPI fetch failed for %s: %s", ticker, exc)
        return []


async def analyze_sentiment(ticker: str) -> tuple[float, str]:
    """
    Analiza sentimiento con OpenAI GPT-4o mini.
    Devuelve (score: -1.0 a 1.0, reasoning: str).
    """
    # 1. Caché
    cached = await _get_cached_sentiment(ticker)
    if cached:
        return cached

    # 2. Fetch noticias
    headlines = await fetch_news_headlines(ticker)
    if not headlines:
        return 0.0, "No news available, using neutral sentiment"

    # 3. Verificar límite (Módulo L)
    openai_calls = await _count_calls_today("openai")
    if openai_calls >= settings.OPENAI_DAILY_CALL_LIMIT:
        logger.warning("OpenAI daily limit reached (%d). Using neutral.", openai_calls)
        return 0.0, "API limit reached, using neutral sentiment"

    # 4. Llamar a GPT-4o mini
    user_content = f"Ticker: {ticker}\nHeadlines:\n" + "\n".join(
        f"- {h[:200]}" for h in headlines[:5]
    )

    try:
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=150,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": user_content},
            ],
        )
        await _increment_call_count("openai")

        raw = response.choices[0].message.content or ""
        parsed = json.loads(raw.strip())
        score = float(max(-1.0, min(1.0, parsed["score"])))
        reasoning = str(parsed.get("reasoning", ""))[:300]

    except json.JSONDecodeError:
        logger.error("OpenAI returned non-JSON for %s", ticker)
        score, reasoning = 0.0, "Analysis parsing error, using neutral"
    except Exception as exc:
        logger.error("OpenAI analysis failed for %s: %s", ticker, exc)
        score, reasoning = 0.0, "Analysis unavailable, using neutral"

    await _save_to_cache(ticker, headlines, score, reasoning)
    return score, reasoning
