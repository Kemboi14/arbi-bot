"""Health check endpoint"""

from fastapi import APIRouter
from datetime import datetime
import structlog

from ..models import HealthResponse
from ...config import settings
from ...db_clients.redis_client import RedisClient
from ...db_clients.supabase_client import SupabaseClient

logger = structlog.get_logger()
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns the status of the API and its dependencies
    """
    services = {}
    
    # Check Redis
    try:
        redis_client = RedisClient()
        await redis_client.ping()
        services["redis"] = "healthy"
    except Exception as e:
        logger.error("health.redis_check_failed", error=str(e))
        services["redis"] = "unhealthy"
    
    # Check Supabase
    try:
        supabase_client = SupabaseClient()
        await supabase_client.health_check()
        services["supabase"] = "healthy"
    except Exception as e:
        logger.error("health.supabase_check_failed", error=str(e))
        services["supabase"] = "unhealthy"
    
    # Overall status
    all_healthy = all(status == "healthy" for status in services.values())
    overall_status = "healthy" if all_healthy else "degraded"
    
    return HealthResponse(
        status=overall_status,
        version="0.1.0",
        services=services,
        timestamp=datetime.utcnow().isoformat()
    )
