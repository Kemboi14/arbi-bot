"""Redis client for ephemeral state and caching"""

from typing import Dict, Any, Optional
import json
import redis.asyncio as redis
import structlog

from ..config import settings

logger = structlog.get_logger()


class RedisClient:
    """
    Redis client for:
    - LangGraph state persistence
    - Job queue management
    - Session data with TTL
    - Real-time metrics caching
    """
    
    _instance = None
    _client: Optional[redis.Redis] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._client = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            logger.info("redis.client_initialized")
    
    async def ping(self) -> bool:
        """Check Redis connection"""
        try:
            await self._client.ping()
            return True
        except Exception as e:
            logger.error("redis.ping_failed", error=str(e))
            return False
    
    async def store_workflow_state(
        self,
        task_id: str,
        state: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> bool:
        """
        Store workflow state in Redis
        
        Args:
            task_id: Task identifier
            state: Workflow state dictionary
            ttl: Time to live in seconds (default from settings)
        """
        try:
            key = f"workflow:state:{task_id}"
            value = json.dumps(state, default=str)
            
            ttl = ttl or settings.langgraph_state_ttl
            
            await self._client.setex(key, ttl, value)
            logger.info("redis.store_workflow_state", task_id=task_id, ttl=ttl)
            return True
        except Exception as e:
            logger.error("redis.store_workflow_state_failed", task_id=task_id, error=str(e))
            return False
    
    async def get_workflow_state(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get workflow state from Redis"""
        try:
            key = f"workflow:state:{task_id}"
            value = await self._client.get(key)
            
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error("redis.get_workflow_state_failed", task_id=task_id, error=str(e))
            return None
    
    async def delete_workflow_state(self, task_id: str) -> bool:
        """Delete workflow state from Redis"""
        try:
            key = f"workflow:state:{task_id}"
            await self._client.delete(key)
            logger.info("redis.delete_workflow_state", task_id=task_id)
            return True
        except Exception as e:
            logger.error("redis.delete_workflow_state_failed", task_id=task_id, error=str(e))
            return False
    
    async def store_telemetry(
        self,
        task_id: str,
        telemetry: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> bool:
        """Store telemetry data"""
        try:
            key = f"telemetry:{task_id}"
            value = json.dumps(telemetry, default=str)
            
            ttl = ttl or settings.redis_ttl
            
            await self._client.setex(key, ttl, value)
            
            # Also add to sorted set for time-based queries
            timestamp = telemetry.get("timestamp", "")
            await self._client.zadd(
                "telemetry:timeline",
                {task_id: timestamp}
            )
            
            logger.info("redis.store_telemetry", task_id=task_id)
            return True
        except Exception as e:
            logger.error("redis.store_telemetry_failed", task_id=task_id, error=str(e))
            return False
    
    async def get_telemetry(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get telemetry data"""
        try:
            key = f"telemetry:{task_id}"
            value = await self._client.get(key)
            
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error("redis.get_telemetry_failed", task_id=task_id, error=str(e))
            return None
    
    async def get_aggregated_metrics(self) -> Dict[str, Any]:
        """Get aggregated metrics from recent telemetry"""
        try:
            # Get recent task IDs from sorted set
            recent_tasks = await self._client.zrevrange("telemetry:timeline", 0, 99)
            
            if not recent_tasks:
                return {"node_performance": {}}
            
            # Aggregate node performance metrics
            node_metrics = {}
            
            for task_id in recent_tasks:
                telemetry = await self.get_telemetry(task_id)
                if not telemetry:
                    continue
                
                for node, metrics in telemetry.get("node_metrics", {}).items():
                    if node not in node_metrics:
                        node_metrics[node] = {
                            "total_duration_ms": 0,
                            "count": 0,
                            "errors": 0
                        }
                    
                    node_metrics[node]["total_duration_ms"] += metrics.get("duration_ms", 0)
                    node_metrics[node]["count"] += 1
            
            # Calculate averages
            for node in node_metrics:
                count = node_metrics[node]["count"]
                if count > 0:
                    node_metrics[node]["avg_duration_ms"] = (
                        node_metrics[node]["total_duration_ms"] / count
                    )
            
            return {"node_performance": node_metrics}
        except Exception as e:
            logger.error("redis.get_aggregated_metrics_failed", error=str(e))
            return {"node_performance": {}}
    
    async def enqueue_job(self, job_data: Dict[str, Any]) -> bool:
        """Add job to processing queue"""
        try:
            value = json.dumps(job_data, default=str)
            await self._client.lpush("job:queue", value)
            logger.info("redis.enqueue_job", job_id=job_data.get("job_id"))
            return True
        except Exception as e:
            logger.error("redis.enqueue_job_failed", error=str(e))
            return False
    
    async def dequeue_job(self, timeout: int = 0) -> Optional[Dict[str, Any]]:
        """Get job from processing queue"""
        try:
            result = await self._client.brpop("job:queue", timeout=timeout)
            if result:
                _, value = result
                return json.loads(value)
            return None
        except Exception as e:
            logger.error("redis.dequeue_job_failed", error=str(e))
            return None
    
    async def set_session(
        self,
        session_id: str,
        data: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> bool:
        """Store session data with TTL"""
        try:
            key = f"session:{session_id}"
            value = json.dumps(data, default=str)
            
            ttl = ttl or settings.redis_ttl
            
            await self._client.setex(key, ttl, value)
            logger.info("redis.set_session", session_id=session_id, ttl=ttl)
            return True
        except Exception as e:
            logger.error("redis.set_session_failed", session_id=session_id, error=str(e))
            return False
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data"""
        try:
            key = f"session:{session_id}"
            value = await self._client.get(key)
            
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error("redis.get_session_failed", session_id=session_id, error=str(e))
            return None
    
    async def close(self):
        """Close Redis connection"""
        if self._client:
            await self._client.close()
            logger.info("redis.connection_closed")
