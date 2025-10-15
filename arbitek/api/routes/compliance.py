"""Compliance checking endpoint"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
import structlog

from ..models import ComplianceCheckResponse
from ...db_clients.supabase_client import SupabaseClient

logger = structlog.get_logger()
router = APIRouter()


@router.get("/compliance/{task_id}", response_model=ComplianceCheckResponse)
async def get_compliance_check(task_id: str):
    """
    Get compliance check details for a specific task
    """
    try:
        supabase_client = SupabaseClient()
        compliance_data = await supabase_client.get_compliance_log(task_id)
        
        if not compliance_data:
            raise HTTPException(
                status_code=404,
                detail=f"Compliance check for task {task_id} not found"
            )
        
        issues = compliance_data.get("issues", [])
        
        return ComplianceCheckResponse(
            task_id=task_id,
            compliance_status=compliance_data.get("compliance_status"),
            issues_count=len(issues),
            issues=issues,
            timestamp=compliance_data.get("timestamp", datetime.utcnow().isoformat())
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_compliance_check.error", task_id=task_id, error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve compliance check: {str(e)}"
        )
