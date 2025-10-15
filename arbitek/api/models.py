"""API request/response models"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class IngestRequest(BaseModel):
    """Request model for /ingest endpoint"""
    task_type: str = Field(..., description="Type of task to execute")
    input_data: Dict[str, Any] = Field(..., description="Input data for the task")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")


class IngestResponse(BaseModel):
    """Response model for /ingest endpoint"""
    task_id: str
    status: str
    message: str


class TaskStatusResponse(BaseModel):
    """Response model for task status"""
    task_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    created_at: str
    updated_at: Optional[str] = None


class RiskAssessmentResponse(BaseModel):
    """Response model for risk assessment"""
    task_id: str
    risk_score: Optional[float]
    risk_level: Optional[str]
    risk_factors: Optional[List[str]]
    timestamp: str


class ComplianceCheckResponse(BaseModel):
    """Response model for compliance check"""
    task_id: str
    compliance_status: Optional[str]
    issues_count: int
    issues: Optional[List[Dict[str, Any]]]
    timestamp: str


class MetricsResponse(BaseModel):
    """Response model for metrics"""
    total_tasks: int
    tasks_by_status: Dict[str, int]
    average_duration: float
    node_performance: Dict[str, Dict[str, float]]
    timestamp: str


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    version: str
    services: Dict[str, str]
    timestamp: str


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    timestamp: str
