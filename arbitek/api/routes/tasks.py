"""Tasks endpoint - Query task status and results"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
import structlog

from ..models import TaskStatusResponse
from ...db_clients.supabase_client import SupabaseClient
from ...db_clients.redis_client import RedisClient

logger = structlog.get_logger()
router = APIRouter()


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """
    Get the status and result of a specific task
    
    First checks Redis for real-time state, then falls back to Supabase
    """
    try:
        # Try Redis first for real-time data
        redis_client = RedisClient()
        workflow_state = await redis_client.get_workflow_state(task_id)
        
        if workflow_state:
            return TaskStatusResponse(
                task_id=task_id,
                status=workflow_state.get("status", "unknown"),
                result=workflow_state.get("result"),
                created_at=workflow_state.get("timestamp"),
                updated_at=datetime.utcnow().isoformat()
            )
        
        # Fall back to Supabase
        supabase_client = SupabaseClient()
        task_data = await supabase_client.get_task(task_id)
        
        if not task_data:
            raise HTTPException(
                status_code=404,
                detail=f"Task {task_id} not found"
            )
        
        return TaskStatusResponse(
            task_id=task_id,
            status=task_data.get("status", "unknown"),
            result=task_data.get("result"),
            created_at=task_data.get("created_at"),
            updated_at=task_data.get("updated_at")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_task_status.error", task_id=task_id, error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve task status: {str(e)}"
        )


@router.get("/tasks", response_model=List[TaskStatusResponse])
async def list_tasks(
    user_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0)
):
    """
    List tasks with optional filtering
    
    Query parameters:
    - user_id: Filter by user
    - status: Filter by status (pending, processing, completed, failed)
    - limit: Maximum number of results (default 50, max 100)
    - offset: Pagination offset
    """
    try:
        supabase_client = SupabaseClient()
        tasks = await supabase_client.list_tasks(
            user_id=user_id,
            status=status,
            limit=limit,
            offset=offset
        )
        
        return [
            TaskStatusResponse(
                task_id=task["task_id"],
                status=task.get("status", "unknown"),
                result=task.get("result"),
                created_at=task.get("created_at"),
                updated_at=task.get("updated_at")
            )
            for task in tasks
        ]
        
    except Exception as e:
        logger.error("list_tasks.error", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list tasks: {str(e)}"
        )
