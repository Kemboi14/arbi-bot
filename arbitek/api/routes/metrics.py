"""Metrics endpoint - System performance metrics"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime, timedelta
import structlog

from ..models import MetricsResponse
from ...db_clients.redis_client import RedisClient
from ...db_clients.supabase_client import SupabaseClient

logger = structlog.get_logger()
router = APIRouter()


@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics(
    hours: int = Query(24, description="Time window in hours", ge=1, le=168)
):
    """
    Get system performance metrics
    
    Returns aggregated metrics for the specified time window
    """
    try:
        supabase_client = SupabaseClient()
        redis_client = RedisClient()
        
        # Calculate time window
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Get task statistics from Supabase
        task_stats = await supabase_client.get_task_statistics(since)
        
        # Get real-time metrics from Redis
        realtime_metrics = await redis_client.get_aggregated_metrics()
        
        # Combine metrics
        total_tasks = task_stats.get("total", 0)
        tasks_by_status = task_stats.get("by_status", {})
        average_duration = task_stats.get("avg_duration", 0.0)
        
        # Node performance from Redis telemetry
        node_performance = realtime_metrics.get("node_performance", {})
        
        return MetricsResponse(
            total_tasks=total_tasks,
            tasks_by_status=tasks_by_status,
            average_duration=average_duration,
            node_performance=node_performance,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error("get_metrics.error", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve metrics: {str(e)}"
        )
