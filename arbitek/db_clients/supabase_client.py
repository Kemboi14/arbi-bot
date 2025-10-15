"""Supabase client for persistent storage"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from supabase import create_client, Client
import structlog

from ..config import settings

logger = structlog.get_logger()


class SupabaseClient:
    """
    Supabase client for durable data storage
    
    Tables:
    - users: User information
    - tasks: Task records and workflow state
    - compliance_logs: Compliance check results
    - risk_scores: Risk assessment data
    - vectors: Vector embeddings for similarity search
    """
    
    _instance = None
    _client: Optional[Client] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._client = create_client(
                settings.supabase_url,
                settings.supabase_key
            )
            logger.info("supabase.client_initialized")
    
    async def health_check(self) -> bool:
        """Check Supabase connection health"""
        try:
            # Simple query to test connection
            result = self._client.table("tasks").select("count", count="exact").limit(1).execute()
            return True
        except Exception as e:
            logger.error("supabase.health_check_failed", error=str(e))
            return False
    
    async def insert_task(self, task_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Insert a new task record"""
        try:
            result = self._client.table("tasks").insert(task_data).execute()
            logger.info("supabase.insert_task", task_id=task_data.get("task_id"))
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.insert_task_failed", error=str(e))
            raise
    
    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task by ID"""
        try:
            result = self._client.table("tasks").select("*").eq("task_id", task_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.get_task_failed", task_id=task_id, error=str(e))
            raise
    
    async def update_task(self, task_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update task record"""
        try:
            updates["updated_at"] = datetime.utcnow().isoformat()
            result = self._client.table("tasks").update(updates).eq("task_id", task_id).execute()
            logger.info("supabase.update_task", task_id=task_id)
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.update_task_failed", task_id=task_id, error=str(e))
            raise
    
    async def list_tasks(
        self,
        user_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """List tasks with optional filtering"""
        try:
            query = self._client.table("tasks").select("*")
            
            if user_id:
                query = query.eq("user_id", user_id)
            if status:
                query = query.eq("status", status)
            
            result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
            return result.data or []
        except Exception as e:
            logger.error("supabase.list_tasks_failed", error=str(e))
            raise
    
    async def insert_compliance_log(self, log_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Insert compliance log entry"""
        try:
            result = self._client.table("compliance_logs").insert(log_data).execute()
            logger.info("supabase.insert_compliance_log", task_id=log_data.get("task_id"))
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.insert_compliance_log_failed", error=str(e))
            raise
    
    async def get_compliance_log(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get compliance log for task"""
        try:
            result = self._client.table("compliance_logs").select("*").eq("task_id", task_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.get_compliance_log_failed", task_id=task_id, error=str(e))
            raise
    
    async def insert_risk_score(self, risk_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Insert risk score record"""
        try:
            result = self._client.table("risk_scores").insert(risk_data).execute()
            logger.info("supabase.insert_risk_score", task_id=risk_data.get("task_id"))
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.insert_risk_score_failed", error=str(e))
            raise
    
    async def get_risk_score(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get risk score for task"""
        try:
            result = self._client.table("risk_scores").select("*").eq("task_id", task_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.get_risk_score_failed", task_id=task_id, error=str(e))
            raise
    
    async def insert_vector(self, vector_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Insert vector embedding"""
        try:
            result = self._client.table("vectors").insert(vector_data).execute()
            logger.info("supabase.insert_vector", task_id=vector_data.get("task_id"))
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("supabase.insert_vector_failed", error=str(e))
            raise
    
    async def get_task_statistics(self, since: datetime) -> Dict[str, Any]:
        """Get task statistics for metrics"""
        try:
            # Get total count
            total_result = self._client.table("tasks").select(
                "count", count="exact"
            ).gte("created_at", since.isoformat()).execute()
            
            total = total_result.count or 0
            
            # Get counts by status
            status_counts = {}
            for status in ["pending", "processing", "completed", "failed"]:
                result = self._client.table("tasks").select(
                    "count", count="exact"
                ).eq("status", status).gte("created_at", since.isoformat()).execute()
                status_counts[status] = result.count or 0
            
            # Calculate average duration (simplified)
            # In production, you'd want a more sophisticated query
            avg_duration = 0.0
            
            return {
                "total": total,
                "by_status": status_counts,
                "avg_duration": avg_duration
            }
        except Exception as e:
            logger.error("supabase.get_task_statistics_failed", error=str(e))
            return {"total": 0, "by_status": {}, "avg_duration": 0.0}
