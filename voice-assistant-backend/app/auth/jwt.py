"""
JWT Token Utilities

Handles creation and verification of access and refresh tokens.
Uses python-jose with HS256 algorithm (configurable via settings).

Access tokens: short-lived (default 30 min), stateless validation
Refresh tokens: long-lived (default 30 days), stored in DB for revocation
"""

from datetime import UTC, datetime, timedelta
from typing import Any, Optional

from jose import JWTError, jwt

from app.config.settings import get_settings
from app.core.logging import get_logger
from app.schemas.auth import TokenPayload

logger = get_logger(__name__)


def create_access_token(
    subject: str,
    extra_claims: Optional[dict[str, Any]] = None,
) -> str:
    """
    Create a signed JWT access token.

    Args:
        subject: The user ID (stored in 'sub' claim).
        extra_claims: Optional additional claims to embed in the token.

    Returns:
        Encoded JWT string.
    """
    settings = get_settings()
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": expire,
        "type": "access",
        **(extra_claims or {}),
    }

    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str) -> str:
    """
    Create a signed JWT refresh token.

    Args:
        subject: The user ID (stored in 'sub' claim).

    Returns:
        Encoded JWT string.
    """
    settings = get_settings()
    now = datetime.now(UTC)
    expire = now + timedelta(days=settings.refresh_token_expire_days)

    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": expire,
        "type": "refresh",
    }

    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[TokenPayload]:
    """
    Decode and validate a JWT token.

    Args:
        token: Raw JWT string.

    Returns:
        TokenPayload if valid, None if expired or tampered.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        return TokenPayload(**payload)
    except JWTError as exc:
        logger.warning("JWT decode failed", error=str(exc))
        return None
