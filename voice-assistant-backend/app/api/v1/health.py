"""
Health Check Endpoint

Provides a deep health check that verifies connectivity to MongoDB and Redis,
not just that the API is responding. Essential for Kubernetes / load balancer probes.
"""

from fastapi import APIRouter, status

from app.database.mongodb import get_client
from app.database.redis import get_redis
from app.schemas.common import APIResponse

router = APIRouter(tags=["System"])


@router.get(
    "/health",
    response_model=APIResponse[dict[str, str]],
    status_code=status.HTTP_200_OK,
)
async def health_check() -> APIResponse[dict[str, str]]:
    """
    Perform a deep health check verifying database connections.
    """
    health_status = {
        "api": "healthy",
        "mongodb": "unknown",
        "redis": "unknown",
    }
    
    # Check MongoDB
    try:
        mongo_client = get_client()
        await mongo_client.admin.command("ping")
        health_status["mongodb"] = "healthy"
    except Exception:
        health_status["mongodb"] = "unhealthy"
        
    # Check Redis
    try:
        redis = get_redis()
        await redis.ping()
        health_status["redis"] = "healthy"
    except Exception:
        health_status["redis"] = "unhealthy"

    is_healthy = all(v == "healthy" for v in health_status.values())
    
    return APIResponse(
        success=is_healthy,
        message="System is healthy" if is_healthy else "System degradation detected",
        data=health_status,
    )
