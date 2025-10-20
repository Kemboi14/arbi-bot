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
    Submit a new task for processing by the AI workflow system

    This endpoint accepts various types of tasks and submits them to the LangGraph-based
    multi-agent workflow engine for asynchronous processing.

    **Supported Task Types:**
    - `document_analysis`: Analyze documents for insights and extract information
    - `code_review`: Perform automated code review and suggestions
    - `data_processing`: Process and transform datasets
    - `risk_assessment`: Evaluate tasks for potential risks and compliance issues

    **Process Flow:**
    1. Task is validated and registered in the system
    2. Task is queued for execution by the appropriate AI agents
    3. Background processing begins immediately
    4. Use the returned `task_id` to monitor progress via `GET /tasks/{task_id}`

    **Response:**
    Returns a task ID immediately. The actual processing happens asynchronously.
    Monitor task status and retrieve results using the task management endpoints.

    **Example:**
    ```json
    {
      "task_type": "document_analysis",
      "input_data": {
        "document_url": "https://example.com/document.pdf",
        "analysis_type": "comprehensive"
      },
      "user_id": "user_123",
      "session_id": "session_abc"
    }
    ```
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
