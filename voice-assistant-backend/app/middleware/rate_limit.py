"""
Rate Limiting Middleware

A simple sliding-window or fixed-window rate limiter using Redis.
Prevents basic abuse/DoS on the API. In a real production setup,
you might use a library like fastapi-limiter, but this demonstrates
how to interact with Redis from middleware cleanly.
"""

import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config.settings import get_settings
from app.core.logging import get_logger
from app.database.redis import get_redis

logger = get_logger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Limits the number of requests a single IP can make within a time window.
    Bypassed for paths that are exempt (like /health).
    """

    EXEMPT_PATHS = {"/docs", "/redoc", "/openapi.json", "/api/v1/health"}

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)

        settings = get_settings()
        client_ip = request.client.host if request.client else "unknown"
        redis_key = f"rate_limit:{client_ip}"

        try:
            redis = get_redis()
            
            # Use Redis pipeline for atomic operations
            async with redis.pipeline(transaction=True) as pipe:
                now = int(time.time())
                window_start = now - settings.rate_limit_window_seconds
                
                # ZSET to store timestamps of requests
                pipe.zremrangebyscore(redis_key, 0, window_start)
                pipe.zadd(redis_key, {str(now): now})
                pipe.zcard(redis_key)
                pipe.expire(redis_key, settings.rate_limit_window_seconds)
                
                results = await pipe.execute()
                request_count = results[2]  # The result of zcard
                
            if request_count > settings.rate_limit_requests:
                logger.warning("Rate limit exceeded", ip=client_ip, path=request.url.path)
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "success": False,
                        "message": "Too many requests. Please try again later.",
                        "errors": []
                    }
                )
                
        except Exception as exc:
            # Fail open if Redis is down, but log the error
            logger.error("Rate limiter failed", error=str(exc))

        response = await call_next(request)
        return response
