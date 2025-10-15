"""Ingest endpoint - Submit jobs to LangGraph engine"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from datetime import datetime
import structlog

from ..models import IngestRequest, IngestResponse
from ...workflow.run import run_workflow

logger = structlog.get_logger()
router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def ingest_task(
    request: IngestRequest,
    background_tasks: BackgroundTasks
):
    """
    Ingest a new task and submit it to the LangGraph workflow engine
    
    The workflow will be executed asynchronously in the background.
    Use the returned task_id to check status via /tasks/{task_id}
    """
    try:
        logger.info(
            "ingest.request",
            task_type=request.task_type,
            user_id=request.user_id
        )
        
        # Add workflow execution to background tasks
        background_tasks.add_task(
            run_workflow,
            task_type=request.task_type,
            input_data=request.input_data,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        # Generate a task ID for tracking
        # In production, this would be generated in run_workflow and returned
        import uuid
        task_id = str(uuid.uuid4())
        
        return IngestResponse(
            task_id=task_id,
            status="accepted",
            message="Task submitted for processing"
        )
        
    except Exception as e:
        logger.error("ingest.error", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to ingest task: {str(e)}"
        )
