"""
Redis Connection Manager

Manages an async Redis connection pool used for:
- JWT refresh token storage and blacklisting
- Rate limiting counters
- Conversation memory caching (LangChain memory backend)
- Session state caching

Uses redis-py's asyncio client (redis.asyncio) for non-blocking I/O.
"""

from typing import Optional

import redis.asyncio as aioredis

from app.core.logging import get_logger

logger = get_logger(__name__)

_redis_client: Optional[aioredis.Redis] = None  # type: ignore[type-arg]


async def init_redis(settings: object) -> None:
    """
    Initialize the async Redis connection pool.

    Args:
        settings: Application settings (must have redis_url and redis_max_connections).
    """
    global _redis_client

    _redis_client = aioredis.from_url(
        str(settings.redis_url),  # type: ignore[attr-defined]
        max_connections=settings.redis_max_connections,  # type: ignore[attr-defined]
        encoding="utf-8",
        decode_responses=True,
    )

    # Verify connectivity with a PING
    await _redis_client.ping()

    logger.debug(
        "Redis connection pool initialized",
        url=str(settings.redis_url),  # type: ignore[attr-defined]
        max_connections=settings.redis_max_connections,  # type: ignore[attr-defined]
    )


async def close_redis() -> None:
    """Close the Redis connection pool and release all resources."""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None
        logger.debug("Redis connection pool closed")


def get_redis() -> aioredis.Redis:  # type: ignore[type-arg]
    """
    Returns the active Redis client.

    Intended for use as a FastAPI dependency via Depends(get_redis).

    Raises:
        RuntimeError: If called before init_redis().
    """
    if _redis_client is None:
        raise RuntimeError("Redis client is not initialized. Call init_redis() first.")
    return _redis_client
