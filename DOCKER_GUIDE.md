# 🐳 Docker Guide for Arbitek Bot

Complete guide to using Docker, Redis, and ChromaDB in your Arbitek Bot system.

## 📋 Table of Contents

1. [What Each Service Does](#what-each-service-does)
2. [Quick Start](#quick-start)
3. [Service Details](#service-details)
4. [Usage Examples](#usage-examples)
5. [Troubleshooting](#troubleshooting)

---

## 🎯 What Each Service Does

### **Redis** (Port 6379)
**Purpose**: Fast in-memory data store

**Use Cases in Arbitek Bot**:
- ✅ **LangGraph State Persistence** - Store workflow states between nodes
- ✅ **Caching** - Cache risk scores, API responses, user sessions
- ✅ **Rate Limiting** - Track API request counts per user
- ✅ **Job Queue** - Manage background tasks
- ✅ **Real-time Telemetry** - Store metrics temporarily

**Example**: When a transaction is being processed through the workflow, each step's state is saved in Redis so the workflow can resume if interrupted.

### **ChromaDB** (Port 8001)
**Purpose**: Vector database for embeddings

**Use Cases in Arbitek Bot**:
- ✅ **Semantic Search** - Find similar transactions by meaning, not just keywords
- ✅ **Pattern Matching** - Identify transactions similar to known fraud patterns
- ✅ **Compliance Rules** - Store and retrieve relevant regulations
- ✅ **Risk Profiles** - Match transactions to historical risk patterns
- ✅ **RAG (Retrieval Augmented Generation)** - Provide context to AI models

**Example**: Store embeddings of past high-risk transactions. When a new transaction comes in, find the 5 most similar historical cases to inform risk assessment.

### **Prometheus** (Port 9090)
**Purpose**: Metrics collection and monitoring

**Use Cases**:
- Track API response times
- Monitor workflow execution counts
- Alert on high error rates
- Track risk assessment metrics

### **Grafana** (Port 3000)
**Purpose**: Visualization dashboards

**Use Cases**:
- Real-time system health dashboards
- Risk assessment trends over time
- API performance monitoring
- Alert visualization

---

## 🚀 Quick Start

### 1. Start Docker Services

```bash
cd /home/nicksonkipkogei/Bot/arbitek-bot

# Start all services
./start_services.sh

# Or manually:
docker-compose -f docker-compose.simple.yml up -d
```

### 2. Verify Services

```bash
# Check all services are running
docker-compose -f docker-compose.simple.yml ps

# Test Redis
docker exec arbitek-redis redis-cli ping
# Should return: PONG

# Test ChromaDB
curl http://localhost:8001/api/v1/heartbeat
# Should return: heartbeat timestamp
```

### 3. Start Your API

```bash
# In another terminal
./start_api.sh
```

### 4. Test the Integration

```bash
# Test Redis connection
python examples/redis_usage.py

# Test ChromaDB connection
python examples/chromadb_usage.py
```

---

## 📊 Service Details

### Redis Configuration

**Connection String**: `redis://localhost:6379/0`

**Data Persistence**: Enabled (AOF - Append Only File)

**Key Patterns Used**:
```
workflow:state:{task_id}     - Workflow states
risk:score:{txn_id}          - Cached risk scores
ratelimit:{user_id}          - Rate limit counters
telemetry:{metric_name}      - Real-time metrics
session:{session_id}         - User sessions
```

**Useful Redis Commands**:
```bash
# Connect to Redis CLI
docker exec -it arbitek-redis redis-cli

# View all keys
KEYS *

# Get a value
GET workflow:state:task_123

# View workflow states
KEYS workflow:*

# Check cache entries
KEYS risk:score:*

# Monitor real-time commands
MONITOR
```

### ChromaDB Configuration

**API Endpoint**: `http://localhost:8001`

**Collections Used**:
- `transaction_patterns` - Historical transaction embeddings
- `compliance_rules` - Regulatory requirements
- `risk_profiles` - Known risk patterns
- `user_behaviors` - User activity patterns

**Useful ChromaDB Operations**:
```python
import chromadb

# Connect
client = chromadb.HttpClient(host="localhost", port=8001)

# List collections
collections = client.list_collections()

# Get collection
collection = client.get_collection("transaction_patterns")

# View collection stats
print(collection.count())  # Number of items
```

---

## 💡 Usage Examples

### Example 1: Store and Retrieve Workflow State

```python
import redis
import json

# Connect to Redis
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Save workflow state
task_id = "task_001"
state = {
    "current_node": "risk_assessment",
    "risk_score": 0.75,
    "data": {"amount": 15000}
}
r.setex(f"workflow:state:{task_id}", 3600, json.dumps(state))

# Retrieve state
retrieved = json.loads(r.get(f"workflow:state:{task_id}"))
print(retrieved)
```

### Example 2: Semantic Search with ChromaDB

```python
import chromadb
import openai

# Connect to ChromaDB
client = chromadb.HttpClient(host="localhost", port=8001)
collection = client.get_or_create_collection("transactions")

# Store transaction with embedding
def store_transaction(txn_id, description, metadata):
    # Generate embedding (using OpenAI/Novita)
    response = openai.Embedding.create(
        input=description,
        model="text-embedding-ada-002"
    )
    embedding = response['data'][0]['embedding']
    
    # Store in ChromaDB
    collection.add(
        ids=[txn_id],
        embeddings=[embedding],
        documents=[description],
        metadatas=[metadata]
    )

# Search for similar transactions
def find_similar(query, n=5):
    # Generate query embedding
    response = openai.Embedding.create(input=query, model="text-embedding-ada-002")
    query_embedding = response['data'][0]['embedding']
    
    # Search
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n
    )
    return results
```

### Example 3: Rate Limiting with Redis

```python
import redis

r = redis.Redis(host='localhost', port=6379)

def check_rate_limit(user_id, max_requests=100, window=60):
    key = f"ratelimit:{user_id}"
    current = r.incr(key)
    
    if current == 1:
        r.expire(key, window)
    
    return current <= max_requests

# Usage
if check_rate_limit("user_123"):
    print("Request allowed")
else:
    print("Rate limit exceeded")
```

---

## 🔧 Management Commands

### Docker Services

```bash
# Start services
docker-compose -f docker-compose.simple.yml up -d

# Stop services
docker-compose -f docker-compose.simple.yml down

# Restart a specific service
docker-compose -f docker-compose.simple.yml restart redis

# View logs
docker-compose -f docker-compose.simple.yml logs -f

# View logs for specific service
docker-compose -f docker-compose.simple.yml logs -f redis

# Check resource usage
docker stats

# Remove all data (WARNING: deletes all stored data)
docker-compose -f docker-compose.simple.yml down -v
```

### Redis Management

```bash
# Backup Redis data
docker exec arbitek-redis redis-cli BGSAVE

# View Redis info
docker exec arbitek-redis redis-cli INFO

# Clear all Redis data (WARNING: destructive)
docker exec arbitek-redis redis-cli FLUSHALL

# Monitor Redis commands in real-time
docker exec -it arbitek-redis redis-cli MONITOR
```

### ChromaDB Management

```bash
# Check ChromaDB health
curl http://localhost:8001/api/v1/heartbeat

# View ChromaDB version
curl http://localhost:8001/api/v1/version

# Backup ChromaDB data
docker cp arbitek-chromadb:/chroma/chroma ./chromadb_backup
```

---

## 🐛 Troubleshooting

### Redis Connection Issues

**Problem**: `ConnectionError: Error connecting to Redis`

**Solutions**:
```bash
# Check if Redis is running
docker ps | grep redis

# Check Redis logs
docker logs arbitek-redis

# Test connection
docker exec arbitek-redis redis-cli ping

# Restart Redis
docker-compose -f docker-compose.simple.yml restart redis
```

### ChromaDB Connection Issues

**Problem**: `Cannot connect to ChromaDB`

**Solutions**:
```bash
# Check if ChromaDB is running
docker ps | grep chroma

# Check ChromaDB logs
docker logs arbitek-chromadb

# Test connection
curl http://localhost:8001/api/v1/heartbeat

# Restart ChromaDB
docker-compose -f docker-compose.simple.yml restart chromadb
```

### Port Already in Use

**Problem**: `Port 6379 is already allocated`

**Solutions**:
```bash
# Find what's using the port
sudo lsof -i :6379

# Kill the process
sudo kill -9 <PID>

# Or change the port in docker-compose.simple.yml
# Change "6379:6379" to "6380:6379"
```

### Docker Not Running

**Problem**: `Cannot connect to Docker daemon`

**Solutions**:
```bash
# Start Docker
sudo systemctl start docker

# Or
sudo service docker start

# Enable Docker to start on boot
sudo systemctl enable docker

# Check Docker status
sudo systemctl status docker
```

---

## 📈 Performance Tips

### Redis Optimization

1. **Use appropriate TTLs** - Set expiration times on cached data
2. **Use pipelining** - Batch multiple commands together
3. **Monitor memory** - Check `INFO memory` regularly
4. **Use appropriate data structures** - Sorted sets for time-series, hashes for objects

### ChromaDB Optimization

1. **Batch insertions** - Add multiple documents at once
2. **Appropriate collection sizes** - Split large datasets into multiple collections
3. **Index tuning** - Adjust `n_results` based on your needs
4. **Regular cleanup** - Remove old/unused embeddings

---

## 🔗 Useful Links

- **Redis Documentation**: https://redis.io/docs/
- **ChromaDB Documentation**: https://docs.trychroma.com/
- **Docker Compose Reference**: https://docs.docker.com/compose/
- **Prometheus Docs**: https://prometheus.io/docs/
- **Grafana Docs**: https://grafana.com/docs/

---

## 📝 Summary

✅ **Redis** - Fast caching and state management  
✅ **ChromaDB** - Vector search for semantic matching  
✅ **Docker** - Easy service orchestration  
✅ **Prometheus** - Metrics collection  
✅ **Grafana** - Visualization dashboards  

**Next Steps**:
1. Start services: `./start_services.sh`
2. Start API: `./start_api.sh`
3. Run examples: `python examples/redis_usage.py`
4. Build your workflows using these services!
