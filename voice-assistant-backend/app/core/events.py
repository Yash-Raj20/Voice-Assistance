"""
Application Lifecycle Events

Defines the lifespan context manager that handles:
- Startup: database connections, logging init, Redis pool, index creation
- Shutdown: graceful cleanup of all connection pools

Using @asynccontextmanager lifespan (FastAPI >= 0.93) instead of the
deprecated on_event decorators for proper async resource management.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from app.config.settings import get_settings
from app.core.logging import configure_logging, get_logger
from app.database.mongodb import close_mongodb, init_mongodb
from app.database.redis import close_redis, init_redis

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    FastAPI lifespan context manager.

    Everything before 'yield' runs on startup.
    Everything after 'yield' runs on shutdown.
    """
    settings = get_settings()

    # ── Startup ──────────────────────────────────────────────────────────────
    configure_logging(
        log_level=settings.log_level,
        is_production=settings.is_production,
    )
    logger.info(
        "Starting AI Voice Assistant",
        version=settings.app_version,
        environment=settings.environment,
    )

    await init_mongodb(settings)
    logger.info("MongoDB connection established", database=settings.mongodb_database)

    await init_redis(settings)
    logger.info("Redis connection established")

    logger.info(
        "Application startup complete",
        host=settings.host,
        port=settings.port,
    )

    yield  # ── Application running ─────────────────────────────────────────

    # ── Shutdown ─────────────────────────────────────────────────────────────
    logger.info("Initiating graceful shutdown")

    await close_redis()
    logger.info("Redis connection closed")

    await close_mongodb()
    logger.info("MongoDB connection closed")

    logger.info("Application shutdown complete")
