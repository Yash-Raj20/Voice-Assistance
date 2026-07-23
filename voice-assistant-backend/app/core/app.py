"""
FastAPI Application Factory

Uses the factory pattern so the app instance can be created with different
configurations (e.g., test vs. production) without importing a global singleton.

This keeps the app testable via TestClient(create_app()) without side effects.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.api.v1.router import api_v1_router
from app.config.settings import get_settings
from app.core.events import lifespan
from app.middleware.logging import LoggingMiddleware
from app.middleware.rate_limit import RateLimitMiddleware


def create_app() -> FastAPI:
    """
    Application factory.

    Returns a fully configured FastAPI instance with:
    - Lifespan (DB/cache init/teardown)
    - Middleware stack (CORS, logging, rate limiting)
    - Versioned API router (/api/v1)
    - OpenAPI/Swagger only in non-production environments
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Production-ready AI Voice Assistant API powered by FastAPI + LangGraph",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        default_response_class=ORJSONResponse,  # Faster JSON serialization
        lifespan=lifespan,
    )

    _register_middleware(app, settings)
    _register_routers(app)

    return app


def _register_middleware(app: FastAPI, settings: object) -> None:
    """Register all middleware in the correct order (outermost first)."""
    # NOTE: FastAPI applies middleware in reverse registration order (LIFO).
    # The last-registered middleware is the outermost (first to process requests).

    # 1. CORS — must be outermost to handle preflight requests
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,  # type: ignore[attr-defined]
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 2. Rate Limiting
    app.add_middleware(RateLimitMiddleware)

    # 3. Request/Response Logging
    app.add_middleware(LoggingMiddleware)


def _register_routers(app: FastAPI) -> None:
    """Mount all versioned API routers."""
    app.include_router(api_v1_router, prefix="/api/v1")
