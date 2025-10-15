"""Risk assessment endpoint"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
import structlog

from ..models import RiskAssessmentResponse
from ...db_clients.supabase_client import SupabaseClient

logger = structlog.get_logger()
router = APIRouter()


@router.get("/risk/{task_id}", response_model=RiskAssessmentResponse)
async def get_risk_assessment(task_id: str):
    """
    Get risk assessment details for a specific task
    """
    try:
        supabase_client = SupabaseClient()
        risk_data = await supabase_client.get_risk_score(task_id)
        
        if not risk_data:
            raise HTTPException(
                status_code=404,
                detail=f"Risk assessment for task {task_id} not found"
            )
        
        return RiskAssessmentResponse(
            task_id=task_id,
            risk_score=risk_data.get("score"),
            risk_level=risk_data.get("level"),
            risk_factors=risk_data.get("factors"),
            timestamp=risk_data.get("timestamp", datetime.utcnow().isoformat())
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_risk_assessment.error", task_id=task_id, error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve risk assessment: {str(e)}"
        )
