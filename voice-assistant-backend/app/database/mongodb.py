"""
MongoDB Connection Manager — Beanie ODM + Motor

Provides async MongoDB initialization via Beanie (which wraps Motor).
All Beanie document models must be registered here so Beanie can set up
their indexes and validators at startup.

The module-level `_client` variable is managed by init/close so that
test fixtures can safely replace the connection without affecting other modules.
"""

from typing import Optional

import motor.motor_asyncio
from beanie import init_beanie

from app.core.logging import get_logger

logger = get_logger(__name__)

_client: Optional[motor.motor_asyncio.AsyncIOMotorClient] = None  # type: ignore[type-arg]


async def init_mongodb(settings: object) -> None:
    """
    Initialize Motor client and register all Beanie document models.

    Args:
        settings: Application settings (must have mongodb_url and mongodb_database).
    """
    global _client

    # Import models here to avoid circular imports at module load time.
    # All document models must be listed here for Beanie to manage their collections.
    from app.models.conversation import Conversation
    from app.models.message import Message
    from app.models.session import Session
    from app.models.user import User

    _client = motor.motor_asyncio.AsyncIOMotorClient(str(settings.mongodb_url))  # type: ignore[attr-defined]

    await init_beanie(
        database=_client[settings.mongodb_database],  # type: ignore[attr-defined]
        document_models=[User, Conversation, Message, Session],
    )

    logger.debug(
        "Beanie initialized",
        models=["User", "Conversation", "Message", "Session"],
        database=settings.mongodb_database,  # type: ignore[attr-defined]
    )


async def close_mongodb() -> None:
    """Close the Motor client and release connection pool resources."""
    global _client
    if _client is not None:
        _client.close()
        _client = None
        logger.debug("Motor client closed")


def get_client() -> motor.motor_asyncio.AsyncIOMotorClient:  # type: ignore[type-arg]
    """
    Returns the active Motor client.

    Raises:
        RuntimeError: If called before init_mongodb().
    """
    if _client is None:
        raise RuntimeError("MongoDB client is not initialized. Call init_mongodb() first.")
    return _client
