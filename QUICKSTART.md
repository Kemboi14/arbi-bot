# ⚡ Quick Start Guide - Arbitek Bot

Get up and running in 5 minutes!

## 🎯 Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Git

## 🚀 Installation

### Step 1: Clone & Setup

```bash
cd arbitek-bot
./scripts/setup.sh
```

This will:
- Create virtual environment
- Install dependencies
- Create `.env` file
- Initialize git repository

### Step 2: Configure Environment

Edit `.env` with your credentials:

```bash
# Minimum required configuration
NOVITA_API_KEY=your_novita_key_here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
```

### Step 3: Setup Database

1. Go to your Supabase project
2. Open SQL Editor
3. Copy content from `config/supabase_schema.sql`
4. Execute the SQL

### Step 4: Start Services

```bash
./scripts/run_all.sh
```

This launches:
- FastAPI backend (port 8000)
- Redis (port 6379)
- Prometheus (port 9090)
- Grafana (port 3000)

## ✅ Verify Installation

### Check Health

```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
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

### View API Documentation

Open in browser: http://localhost:8000/docs

## 🧪 Test Workflow

### Option 1: Using Script

```bash
./scripts/test_workflow.sh
```

### Option 2: Manual Test

```bash
# Submit a task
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

# Response will include task_id
# {"task_id": "abc-123", "status": "accepted"}

# Check task status
curl http://localhost:8000/api/v1/tasks/abc-123
```

### Option 3: Python CLI

```bash
source venv/bin/activate
python -m arbitek.workflow.run \
  --task validate_market_risk \
  --amount 25000 \
  --user-id test_user
```

## 📊 Access Dashboards

### Grafana
- URL: http://localhost:3000
- Username: `admin`
- Password: `admin`
- Dashboard: Pre-configured with LangGraph metrics

### Prometheus
- URL: http://localhost:9090
- Query examples:
  - `arbitek_workflow_executions_total`
  - `arbitek_risk_assessments_total`
  - `arbitek_node_duration_seconds`

## 🎨 Example Workflows

### Low-Risk Transaction

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {"amount": 500}
  }'
```

Expected: Risk level = "low", Compliance = "passed"

### High-Risk Transaction

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {"amount": 50000}
  }'
```

Expected: Risk level = "high", Alert sent

### Compliance Failure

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

Expected: Compliance = "failed"

## 🔍 Monitoring

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api

# Last 100 lines
docker-compose logs --tail=100 api
```

### Check Metrics

```bash
# System metrics
curl http://localhost:8000/api/v1/metrics

# Prometheus metrics
curl http://localhost:8000/metrics
```

### Redis State

```bash
# Connect to Redis
docker-compose exec redis redis-cli

# View workflow states
KEYS workflow:*

# View telemetry
KEYS telemetry:*
```

## 🛑 Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Stop specific service
docker-compose stop api
```

## 🔧 Development Mode

### Run API Locally (without Docker)

```bash
# Start Redis separately
docker-compose up -d redis

# Activate venv
source venv/bin/activate

# Run API with hot reload
uvicorn arbitek.api.app:app --reload --port 8000
```

### Run Tests

```bash
pytest tests/ -v
```

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Docker Issues

```bash
# Rebuild containers
docker-compose build --no-cache

# Remove all containers and start fresh
docker-compose down -v
docker-compose up -d --build
```

### Environment Variables Not Loading

```bash
# Verify .env exists
ls -la .env

# Check Docker can read it
docker-compose config
```

### Database Connection Failed

```bash
# Test Supabase connection
curl https://your-project.supabase.co/rest/v1/

# Verify credentials in .env
cat .env | grep SUPABASE
```

## 📚 Next Steps

1. **Read Full Documentation**: See `README.md`
2. **Explore API**: http://localhost:8000/docs
3. **Customize Workflows**: Edit `arbitek/workflow/nodes.py`
4. **Add VLM Integration**: Setup FastVLM or use Novita API
5. **Deploy to Production**: See `DEPLOYMENT.md`

## 💡 Tips

- Use `.env.example` as a template
- Check logs first when troubleshooting
- Test locally before deploying
- Monitor Grafana dashboards regularly
- Keep dependencies updated

## 🆘 Getting Help

- **Documentation**: `README.md`, `DEPLOYMENT.md`
- **Issues**: GitHub Issues
- **API Docs**: http://localhost:8000/docs
- **Logs**: `docker-compose logs -f`

---

**You're all set! Start building with Arbitek Bot! 🚀**
