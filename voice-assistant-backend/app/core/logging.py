"""
Structured Logging Configuration

Uses structlog for JSON-structured, context-aware logging throughout the application.
In development, output is rendered as colored console text for readability.
In production, output is pure JSON for ingestion by log aggregators (e.g., Datadog, GCP Logging).
"""

import logging
import sys

import structlog


def configure_logging(log_level: str = "INFO", is_production: bool = False) -> None:
    """
    Configure structlog and the stdlib logging bridge.

    Should be called once at application startup (in the lifespan handler),
    before any other module emits log messages.

    Args:
        log_level: The minimum log level to emit ("DEBUG", "INFO", etc.).
        is_production: When True, renders JSON; when False, renders colored console text.
    """
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
    ]

    if is_production:
        # JSON renderer for structured log ingestion
        renderer: structlog.types.Processor = structlog.processors.JSONRenderer()
    else:
        # Pretty renderer for local development
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers = [handler]
    root_logger.setLevel(log_level.upper())

    # Suppress noisy third-party loggers
    for noisy_logger in ("uvicorn.access", "motor", "beanie"):
        logging.getLogger(noisy_logger).setLevel(logging.WARNING)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """
    Returns a module-level structlog logger.

    Usage:
        from app.core.logging import get_logger
        logger = get_logger(__name__)
        logger.info("User authenticated", user_id=str(user.id))
    """
    return structlog.get_logger(name)
