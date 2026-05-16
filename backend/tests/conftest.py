"""
tests/conftest.py
Fixtures compartidos para todos los tests.
"""
import pytest
import os

# Usar DB en memoria para tests — no tocar la DB real
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("OPENAI_API_KEY",  "sk-test-fake-key-for-testing")
os.environ.setdefault("NEWSAPI_KEY",     "test-newsapi-key")
os.environ.setdefault("SECRET_KEY",      "test-secret-key-32-chars-minimum!!")
os.environ.setdefault("ENVIRONMENT",     "test")
os.environ.setdefault("OPENAI_DAILY_CALL_LIMIT", "50")

pytest_plugins = ("anyio",)
