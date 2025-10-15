"""Workflow state definitions for LangGraph"""

from typing import TypedDict, Optional, Dict, Any, List
from datetime import datetime


class WorkflowState(TypedDict):
    """State object passed between LangGraph nodes"""
    
    # Input data
    task_id: str
    task_type: str
    input_data: Dict[str, Any]
    
    # Processing metadata
    timestamp: str
    user_id: Optional[str]
    session_id: Optional[str]
    
    # VLM outputs
    vlm_results: Optional[Dict[str, Any]]
    extracted_entities: Optional[List[Dict[str, Any]]]
    
    # Risk validation
    risk_score: Optional[float]
    risk_level: Optional[str]  # low, medium, high, critical
    risk_factors: Optional[List[str]]
    risk_validated: bool
    
    # Compliance checking
    compliance_status: Optional[str]  # passed, failed, review_required
    compliance_issues: Optional[List[Dict[str, Any]]]
    compliance_checked: bool
    
    # Persistence
    persisted: bool
    database_id: Optional[str]
    
    # Alerts
    alerts_sent: bool
    alert_channels: Optional[List[str]]
    
    # Telemetry & feedback
    node_metrics: Dict[str, Dict[str, Any]]
    errors: List[Dict[str, Any]]
    retry_count: int
    
    # Final status
    status: str  # pending, processing, completed, failed
    result: Optional[Dict[str, Any]]


def create_initial_state(
    task_id: str,
    task_type: str,
    input_data: Dict[str, Any],
    user_id: Optional[str] = None,
    session_id: Optional[str] = None
) -> WorkflowState:
    """Create initial workflow state"""
    return WorkflowState(
        task_id=task_id,
        task_type=task_type,
        input_data=input_data,
        timestamp=datetime.utcnow().isoformat(),
        user_id=user_id,
        session_id=session_id,
        vlm_results=None,
        extracted_entities=None,
        risk_score=None,
        risk_level=None,
        risk_factors=None,
        risk_validated=False,
        compliance_status=None,
        compliance_issues=None,
        compliance_checked=False,
        persisted=False,
        database_id=None,
        alerts_sent=False,
        alert_channels=None,
        node_metrics={},
        errors=[],
        retry_count=0,
        status="pending",
        result=None
    )
