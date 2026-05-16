"""
app/core/security.py
Auth helpers: JWT con PyJWT (no python-jose), bcrypt passwords.
Capa 1 §2 + Módulo A.
"""
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt

from app.core.config import get_settings

settings = get_settings()


# ── Passwords ──────────────────────────────────────────────────────────────


def hash_password(plain: str) -> str:
    """Hash con bcrypt — salt automático. Nunca MD5/SHA1/SHA256 solos."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ── JWT ────────────────────────────────────────────────────────────────────


def create_access_token(
    subject: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Crea un JWT con:
    - sub: identificador del sujeto
    - jti: ID único para poder revocar tokens específicos
    - exp: expiración corta (30 min por defecto)
    - iat: timestamp de creación
    Todos timezone-aware en UTC — Capa 1 §15.
    """
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))

    payload = {
        "sub": subject,
        "jti": str(uuid.uuid4()),
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict:
    """
    Decodifica y valida el JWT.
    Lanza jwt.ExpiredSignatureError o jwt.InvalidTokenError si es inválido.
    """
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
