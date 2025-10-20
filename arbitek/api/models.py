"""API request/response models"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class IngestRequest(BaseModel):
    """Request model for task ingestion endpoint"""
    task_type: str = Field(
        ...,
        description="Type of task to execute (e.g., 'document_analysis', 'code_review', 'data_processing')",
        examples=["document_analysis"]
    )
    input_data: Dict[str, Any] = Field(
        ...,
        description="Input data required for the task execution",
        examples=[{
            "document_url": "https://example.com/document.pdf",
            "analysis_type": "comprehensive",
            "priority": "high"
        }]
    )
    user_id: Optional[str] = Field(
        None,
        description="Unique identifier for the user submitting the task",
        examples=["user_12345"]
    )
    session_id: Optional[str] = Field(
        None,
        description="Session identifier for tracking related tasks",
        examples=["session_abc123"]
    )

    class Config:
        schema_extra = {
            "example": {
                "task_type": "document_analysis",
                "input_data": {
                    "document_url": "https://example.com/document.pdf",
                    "analysis_type": "comprehensive",
                    "priority": "high"
                },
                "user_id": "user_12345",
                "session_id": "session_abc123"
            }
        }


class IngestResponse(BaseModel):
    """Response model for successful task ingestion"""
    task_id: str = Field(
        ...,
        description="Unique identifier for the submitted task",
        examples=["task_550e8400-e29b-41d4-a716-446655440000"]
    )
    status: str = Field(
        ...,
        description="Initial status of the task",
        examples=["pending"]
    )
    message: str = Field(
        ...,
        description="Confirmation message",
        examples=["Task submitted successfully"]
    )

    class Config:
        schema_extra = {
            "example": {
                "task_id": "task_550e8400-e29b-41d4-a716-446655440000",
                "status": "pending",
                "message": "Task submitted successfully"
            }
        }


class TaskStatusResponse(BaseModel):
    """Response model for task status queries"""
    task_id: str = Field(
        ...,
        description="Unique identifier for the task",
        examples=["task_550e8400-e29b-41d4-a716-446655440000"]
    )
    status: str = Field(
        ...,
        description="Current status of the task",
        examples=["completed", "running", "failed", "pending"]
    )
    result: Optional[Dict[str, Any]] = Field(
        None,
        description="Task execution result (only present when task is completed)"
    )
    created_at: str = Field(
        ...,
        description="Task creation timestamp in ISO format",
        examples=["2024-01-15T10:30:00Z"]
    )
    updated_at: Optional[str] = Field(
        None,
        description="Last update timestamp in ISO format",
        examples=["2024-01-15T10:35:00Z"]
    )

    class Config:
        schema_extra = {
            "example": {
                "task_id": "task_550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "result": {
                    "analysis": "Document processed successfully",
                    "confidence_score": 0.95,
                    "processing_time_seconds": 45.2
                },
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:35:00Z"
            }
        }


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
    """Response model for system health checks"""
    status: str = Field(
        ...,
        description="Overall system health status",
        examples=["healthy", "degraded", "unhealthy"]
    )
    version: str = Field(
        ...,
        description="API version",
        examples=["0.1.0"]
    )
    services: Dict[str, str] = Field(
        ...,
        description="Health status of individual services",
        examples=[{
            "redis": "healthy",
            "database": "healthy",
            "chromadb": "healthy",
            "prometheus": "healthy"
        }]
    )
    timestamp: str = Field(
        ...,
        description="Health check timestamp in ISO format",
        examples=["2024-01-15T10:30:00Z"]
    )

    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "version": "0.1.0",
                "services": {
                    "redis": "healthy",
                    "database": "healthy",
                    "chromadb": "healthy",
                    "prometheus": "healthy"
                },
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    timestamp: str


class LoginRequest(BaseModel):
    """Login request payload"""

    username: str = Field(
        ...,
        description="Username for authentication",
        examples=["admin"],
        min_length=1,
    )
    password: str = Field(
        ...,
        description="Password for authentication",
        examples=["password"],
        min_length=1,
    )


class LoginResponse(BaseModel):
    """Login response containing JWT token"""

    access_token: str = Field(
        ...,
        description="Signed JWT access token",
    )
    token_type: str = Field(
        default="bearer",
        description="Token type indicates Bearer authentication",
        examples=["bearer"],
    )
    expires_in: int = Field(
        ...,
        description="Token expiration in seconds",
        examples=[3600],
    )
