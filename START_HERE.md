# 🚀 START HERE - Complete Setup Guide

Your complete guide to getting Arbitek Bot running in 5 minutes!

## ✅ Prerequisites Check

Before starting, make sure you have:
- [x] Python 3.12 installed
- [x] Docker installed
- [x] Novita API key configured
- [x] Supabase database setup
- [x] JWT secret generated

---

## 🎯 Step-by-Step Startup

### Step 1: Start Docker Services (Required)

```bash
cd /home/nicksonkipkogei/Bot/arbitek-bot

# Start Redis, ChromaDB, Prometheus, Grafana
./start_services.sh
```

**What this does**:
- ✅ Starts Redis on port 6379 (for caching & state)
- ✅ Starts ChromaDB on port 8001 (for vector search)
- ✅ Starts Prometheus on port 9090 (for metrics)
- ✅ Starts Grafana on port 3000 (for dashboards)

**Verify it worked**:
```bash
# Check all services are running
docker ps

# You should see 4 containers running:
# - arbitek-redis
# - arbitek-chromadb
# - arbitek-prometheus
# - arbitek-grafana
```

---

### Step 2: Start the API Server

```bash
# In the same directory or a new terminal
./start_api.sh
```

**What this does**:
- ✅ Activates Python 3.12 virtual environment
- ✅ Starts FastAPI server on port 8000
- ✅ Enables hot-reload for development

**Verify it worked**:
```bash
# In another terminal
curl http://localhost:8000/api/v1/health

# Should return:
# {"status":"healthy","version":"0.1.0","services":{...}}
```

---

### Step 3: Access the System

Once both services are running, you can access:

| Service | URL | Purpose |
|---------|-----|---------|
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **Health Check** | http://localhost:8000/api/v1/health | System health status |
| **Metrics** | http://localhost:8000/metrics | Prometheus metrics |
| **ChromaDB** | http://localhost:8001 | Vector database API |
| **Prometheus** | http://localhost:9090 | Metrics dashboard |
| **Grafana** | http://localhost:3000 | Monitoring dashboards (admin/admin) |

---

## 🧪 Test the System

### Test 1: Health Check

```bash
curl http://localhost:8000/api/v1/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "services": {
    "redis": "healthy",
    "supabase": "healthy"
  }
}
```

### Test 2: Submit a Workflow Task

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {
      "amount": 15000,
      "type": "wire_transfer",
      "user_id": "test_user"
    }
  }'
```

**Expected Response**:
```json
{
  "task_id": "abc-123-xyz",
  "status": "accepted",
  "message": "Task queued for processing"
}
```

### Test 3: Check Task Status

```bash
# Use the task_id from the previous response
curl http://localhost:8000/api/v1/tasks/abc-123-xyz
```

### Test 4: Redis Integration

```bash
cd /home/nicksonkipkogei/Bot/arbitek-bot
source venv/bin/activate
python examples/redis_usage.py
```

### Test 5: ChromaDB Integration

```bash
python examples/chromadb_usage.py
```

---

## 📊 What Each Component Does

### **Your API (Port 8000)**
- Receives transaction validation requests
- Orchestrates LangGraph workflows
- Performs risk assessment & compliance checks
- Returns results to clients

### **Redis (Port 6379)**
- Stores workflow states between nodes
- Caches risk scores and API responses
- Manages rate limiting
- Tracks real-time metrics

### **ChromaDB (Port 8001)**
- Stores transaction pattern embeddings
- Enables semantic search for similar transactions
- Matches transactions to known risk patterns
- Provides context for AI decisions

### **Prometheus (Port 9090)**
- Collects metrics from your API
- Tracks response times, error rates
- Monitors workflow execution counts

### **Grafana (Port 3000)**
- Visualizes metrics from Prometheus
- Shows real-time system health
- Displays risk assessment trends

---

## 🛑 Stop the System

### Stop API Server
```bash
# Press Ctrl+C in the terminal running start_api.sh
```

### Stop Docker Services
```bash
docker-compose -f docker-compose.simple.yml down

# Or use the script:
docker-compose -f docker-compose.simple.yml stop
```

### Stop Everything and Remove Data
```bash
# WARNING: This deletes all cached data and workflow states
docker-compose -f docker-compose.simple.yml down -v
```

---

## 🔄 Restart the System

```bash
# Restart Docker services
docker-compose -f docker-compose.simple.yml restart

# Or restart specific service
docker-compose -f docker-compose.simple.yml restart redis

# Restart API (just run start_api.sh again)
./start_api.sh
```

---

## 📝 Common Workflows

### Workflow 1: Low-Risk Transaction
```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {"amount": 500}
  }'
```
**Expected**: Risk level = "low", Compliance = "passed"

### Workflow 2: High-Risk Transaction
```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {"amount": 50000, "type": "offshore_transfer"}
  }'
```
**Expected**: Risk level = "high", Alert sent

### Workflow 3: Compliance Failure
```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {
      "amount": 10000,
      "pii_data": "sensitive info",
      "pii_masked": false
    }
  }'
```
**Expected**: Compliance = "failed"

---

## 🐛 Troubleshooting

### Problem: Docker services won't start

**Solution**:
```bash
# Start Docker daemon
sudo systemctl start docker

# Or
sudo service docker start

# Then try again
./start_services.sh
```

### Problem: API won't start - Import errors

**Solution**:
```bash
# Reinstall dependencies
source venv/bin/activate
pip install -r requirements-core.txt

# Try starting again
./start_api.sh
```

### Problem: Port already in use

**Solution**:
```bash
# Find what's using the port
sudo lsof -i :8000

# Kill the process
sudo kill -9 <PID>

# Or change the port in start_api.sh
# Edit: uvicorn ... --port 8001
```

### Problem: Redis connection failed

**Solution**:
```bash
# Check if Redis is running
docker ps | grep redis

# Check Redis logs
docker logs arbitek-redis

# Restart Redis
docker-compose -f docker-compose.simple.yml restart redis
```

### Problem: ChromaDB not responding

**Solution**:
```bash
# Check if ChromaDB is running
docker ps | grep chroma

# Check logs
docker logs arbitek-chromadb

# Restart ChromaDB
docker-compose -f docker-compose.simple.yml restart chromadb
```

---

## 📚 Next Steps

1. ✅ **Read the guides**:
   - `DOCKER_GUIDE.md` - Deep dive into Docker services
   - `QUICKSTART.md` - Quick reference guide
   - `README.md` - Full documentation

2. ✅ **Explore the API**:
   - Open http://localhost:8000/docs
   - Try different endpoints
   - Test various transaction scenarios

3. ✅ **Customize workflows**:
   - Edit `arbitek/workflow/nodes.py`
   - Add custom risk assessment logic
   - Integrate additional data sources

4. ✅ **Monitor the system**:
   - Open Grafana: http://localhost:3000
   - Create custom dashboards
   - Set up alerts

5. ✅ **Deploy to production**:
   - See `DEPLOYMENT.md`
   - Use Railway, Render, or AWS
   - Configure production environment

---

## 🎉 You're All Set!

Your Arbitek Bot is now running with:
- ✅ FastAPI backend
- ✅ LangGraph workflows
- ✅ Redis caching
- ✅ ChromaDB vector search
- ✅ Prometheus monitoring
- ✅ Grafana dashboards

**Happy building! 🚀**

---

## 💡 Quick Reference

```bash
# Start everything
./start_services.sh && ./start_api.sh

# Stop everything
docker-compose -f docker-compose.simple.yml down
# Press Ctrl+C to stop API

# View logs
docker-compose -f docker-compose.simple.yml logs -f

# Test API
curl http://localhost:8000/api/v1/health

# Access docs
open http://localhost:8000/docs
```
