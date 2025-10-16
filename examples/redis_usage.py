"""
Example: Using Redis for Caching and State Management in Arbitek Bot

Redis is used for:
- Caching API responses and risk scores
- Storing LangGraph workflow states
- Rate limiting and session management
- Real-time telemetry data
"""

import redis
import json
import time
from typing import Dict, Any, Optional

# Initialize Redis client
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)


class WorkflowStateManager:
    """Manage LangGraph workflow states in Redis"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.state_prefix = "workflow:state:"
        self.ttl = 3600  # 1 hour
    
    def save_state(self, task_id: str, state: Dict[str, Any]):
        """Save workflow state"""
        key = f"{self.state_prefix}{task_id}"
        self.redis.setex(
            key,
            self.ttl,
            json.dumps(state)
        )
        print(f"✅ Saved state for task: {task_id}")
    
    def get_state(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve workflow state"""
        key = f"{self.state_prefix}{task_id}"
        data = self.redis.get(key)
        if data:
            return json.loads(data)
        return None
    
    def delete_state(self, task_id: str):
        """Delete workflow state"""
        key = f"{self.state_prefix}{task_id}"
        self.redis.delete(key)
        print(f"🗑️  Deleted state for task: {task_id}")


class RiskScoreCache:
    """Cache risk assessment results"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.cache_prefix = "risk:score:"
        self.ttl = 300  # 5 minutes
    
    def cache_score(self, transaction_id: str, risk_data: Dict[str, Any]):
        """Cache risk score"""
        key = f"{self.cache_prefix}{transaction_id}"
        self.redis.setex(
            key,
            self.ttl,
            json.dumps(risk_data)
        )
        print(f"💾 Cached risk score for: {transaction_id}")
    
    def get_cached_score(self, transaction_id: str) -> Optional[Dict[str, Any]]:
        """Get cached risk score"""
        key = f"{self.cache_prefix}{transaction_id}"
        data = self.redis.get(key)
        if data:
            print(f"⚡ Cache hit for: {transaction_id}")
            return json.loads(data)
        print(f"❌ Cache miss for: {transaction_id}")
        return None


class RateLimiter:
    """Rate limiting using Redis"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.limit_prefix = "ratelimit:"
    
    def check_rate_limit(
        self,
        user_id: str,
        max_requests: int = 100,
        window_seconds: int = 60
    ) -> bool:
        """Check if user is within rate limit"""
        key = f"{self.limit_prefix}{user_id}"
        
        # Increment counter
        current = self.redis.incr(key)
        
        # Set expiry on first request
        if current == 1:
            self.redis.expire(key, window_seconds)
        
        # Check limit
        if current > max_requests:
            print(f"🚫 Rate limit exceeded for user: {user_id}")
            return False
        
        print(f"✅ Rate limit OK: {current}/{max_requests} requests")
        return True


class TelemetryCollector:
    """Collect real-time telemetry data"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.telemetry_prefix = "telemetry:"
    
    def record_metric(self, metric_name: str, value: float):
        """Record a metric value"""
        key = f"{self.telemetry_prefix}{metric_name}"
        timestamp = int(time.time())
        
        # Store as sorted set with timestamp as score
        self.redis.zadd(key, {str(value): timestamp})
        
        # Keep only last 1000 entries
        self.redis.zremrangebyrank(key, 0, -1001)
        
        print(f"📊 Recorded metric: {metric_name} = {value}")
    
    def get_recent_metrics(self, metric_name: str, count: int = 10):
        """Get recent metric values"""
        key = f"{self.telemetry_prefix}{metric_name}"
        values = self.redis.zrange(key, -count, -1, withscores=True)
        return [(float(v), int(s)) for v, s in values]


# Example Usage
if __name__ == "__main__":
    print("🎯 Redis Example - State Management & Caching\n")
    
    # Test connection
    try:
        redis_client.ping()
        print("✅ Connected to Redis\n")
    except redis.ConnectionError:
        print("❌ Failed to connect to Redis. Make sure it's running!")
        exit(1)
    
    print("="*60)
    
    # 1. Workflow State Management
    print("\n1️⃣  Workflow State Management")
    print("-" * 60)
    state_manager = WorkflowStateManager(redis_client)
    
    task_id = "task_12345"
    workflow_state = {
        "current_node": "risk_assessment",
        "risk_score": 0.75,
        "compliance_status": "pending",
        "data": {"amount": 15000, "type": "wire_transfer"}
    }
    
    state_manager.save_state(task_id, workflow_state)
    retrieved_state = state_manager.get_state(task_id)
    print(f"📥 Retrieved state: {json.dumps(retrieved_state, indent=2)}")
    
    print("\n" + "="*60)
    
    # 2. Risk Score Caching
    print("\n2️⃣  Risk Score Caching")
    print("-" * 60)
    cache = RiskScoreCache(redis_client)
    
    txn_id = "txn_67890"
    risk_data = {
        "score": 0.85,
        "level": "high",
        "factors": ["large_amount", "offshore_transfer"]
    }
    
    cache.cache_score(txn_id, risk_data)
    
    # First retrieval (cache hit)
    cached = cache.get_cached_score(txn_id)
    print(f"📥 Cached data: {json.dumps(cached, indent=2)}")
    
    # Second retrieval (still cached)
    cached_again = cache.get_cached_score(txn_id)
    
    print("\n" + "="*60)
    
    # 3. Rate Limiting
    print("\n3️⃣  Rate Limiting")
    print("-" * 60)
    limiter = RateLimiter(redis_client)
    
    user_id = "user_123"
    for i in range(5):
        allowed = limiter.check_rate_limit(user_id, max_requests=3, window_seconds=60)
        if not allowed:
            print(f"   Request {i+1}: BLOCKED")
        else:
            print(f"   Request {i+1}: ALLOWED")
    
    print("\n" + "="*60)
    
    # 4. Telemetry Collection
    print("\n4️⃣  Telemetry Collection")
    print("-" * 60)
    telemetry = TelemetryCollector(redis_client)
    
    # Record some metrics
    for i in range(5):
        telemetry.record_metric("api_response_time", 0.1 + i * 0.05)
        time.sleep(0.1)
    
    # Retrieve recent metrics
    recent = telemetry.get_recent_metrics("api_response_time", count=5)
    print(f"\n📈 Recent metrics:")
    for value, timestamp in recent:
        print(f"   {value:.3f}s at {timestamp}")
    
    print("\n" + "="*60)
    print("\n✅ All Redis operations completed successfully!")
