# 🧠 Arbitek Bot — LangGraph Multi-Agent Workflow System

A sophisticated multi-agent workflow system built on **LangGraph**, integrating Vision Language Models (VLMs), risk assessment, compliance checking, and real-time monitoring.

## 🌟 Features

### Core Capabilities
- **LangGraph Orchestration**: Intelligent workflow engine with state management
- **Multi-Node Pipeline**: Risk Validator → Compliance Checker → Persistor → Alert Manager → Telemetry
- **VLM Integration**: Apple FastVLM + Novita AI API for OCR, classification, and entity extraction
- **Dual Storage**: Supabase (persistent) + Redis (ephemeral state)
- **Vector Search**: ChromaDB for embeddings and similarity search
- **Real-time Monitoring**: Prometheus metrics + Grafana dashboards
- **Security First**: JWT auth, PII masking, audit trails, RLS policies

### Workflow Nodes
1. **Risk Validator**: Analyzes transactions and computes risk scores
2. **Compliance Checker**: Validates against regulatory requirements
3. **Supabase Persistor**: Stores results in durable database
4. **Alert Manager**: Sends notifications via Slack/Email for critical events
5. **Telemetry**: Collects metrics and provides feedback loops

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                         │
│  /ingest  /tasks  /risk  /compliance  /metrics  /health    │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  LangGraph Orchestrator                     │
│                                                             │
│  [Input] → [Risk Validator] → [Compliance Checker]        │
│         → [Supabase Persistor] → [Alert Manager]          │
│         → [Telemetry + Feedback Loop] → [End]             │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
    ┌──────┐    ┌──────────┐   ┌─────────┐
    │Redis │    │ Supabase │   │ VLM API │
    │State │    │ Postgres │   │ Novita  │
    └──────┘    └──────────┘   └─────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
┌──────────────┐ ┌─────────┐ ┌──────────┐
│ Prometheus   │ │ Grafana │ │AlertMgr  │
│   Metrics    │ │Dashboard│ │  Slack   │
└──────────────┘ └─────────┘ └──────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Supabase account
- Novita AI API key

### 1. Clone and Setup

```bash
cd arbitek-bot
chmod +x scripts/*.sh
./scripts/setup.sh
```

### 2. Configure Environment

Edit `.env` with your credentials:

```bash
# Required
NOVITA_API_KEY=your_novita_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
JWT_SECRET_KEY=your_secret_key

# Optional (defaults provided)
REDIS_URL=redis://localhost:6379/0
SLACK_WEBHOOK_URL=your_slack_webhook
```

### 3. Setup Database

Run the SQL schema in your Supabase SQL editor:

```bash
cat config/supabase_schema.sql
# Copy and execute in Supabase
```

### 4. Start All Services

```bash
./scripts/run_all.sh
```

This launches:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### 5. Test Workflow

```bash
# Via script
./scripts/test_workflow.sh

# Or manually
python -m arbitek.workflow.run --task validate_market_risk --amount 15000
```

## 📡 API Endpoints

### Ingest
```bash
POST /api/v1/ingest
{
  "task_type": "validate_transaction",
  "input_data": {
    "amount": 10000,
    "type": "wire_transfer"
  },
  "user_id": "user_123"
}
```

### Task Status
```bash
GET /api/v1/tasks/{task_id}
```

### Risk Assessment
```bash
GET /api/v1/risk/{task_id}
```

### Compliance Check
```bash
GET /api/v1/compliance/{task_id}
```

### Metrics
```bash
GET /api/v1/metrics?hours=24
```

### Health Check
```bash
GET /api/v1/health
```

## 🔧 Development

### Local Development (without Docker)

```bash
# Activate virtual environment
source venv/bin/activate

# Start Redis (required)
redis-server

# Start API
uvicorn arbitek.api.app:app --reload --port 8000

# Run workflow directly
python -m arbitek.workflow.run --task test_task --amount 5000
```

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
# Format code
black arbitek/

# Lint
ruff check arbitek/
```

## 📊 Monitoring & Observability

### Prometheus Metrics

Available at `/metrics`:
- `arbitek_workflow_executions_total` - Total workflow runs
- `arbitek_workflow_duration_seconds` - Workflow execution time
- `arbitek_node_executions_total` - Node execution counts
- `arbitek_risk_assessments_total` - Risk assessments by level
- `arbitek_compliance_checks_total` - Compliance check results
- `arbitek_alerts_sent_total` - Alerts sent by channel

### Grafana Dashboards

Pre-configured dashboard includes:
- Workflow execution rate and duration
- Node performance metrics
- Risk level distribution
- Compliance status
- Active tasks gauge
- Alert statistics

### Alerts

Configured in `config/alerts.yml`:
- High error rate
- Critical risk detected
- Compliance failures
- Slow workflow execution
- API downtime

## 🔐 Security

### Authentication
- JWT tokens for API access
- API key support for service-to-service
- Row-level security in Supabase

### PII Protection
- Automatic PII masking in logs
- Secure credential management via Railway secrets
- Audit trails for all actions

### Data Security
- Redis TTL for session data
- Encrypted connections
- Secure logging schema

## 🎯 VLM Integration

### FastVLM (Apple ml-fastvlm)
```python
from arbitek.vlm import VLMClient

client = VLMClient()
result = await client.extract_text(image)
```

### Novita AI API
Supports:
- OCR (text extraction)
- Image classification
- Entity extraction
- Vision-language understanding

**Note**: FastVLM is currently a placeholder. To use the actual model:
1. Clone: https://github.com/apple/ml-fastvlm
2. Install dependencies
3. Update `arbitek/vlm/fastvlm.py` with real implementation

## 📦 Project Structure

```
arbitek-bot/
├── arbitek/
│   ├── api/              # FastAPI backend
│   │   ├── routes/       # API endpoints
│   │   ├── middleware.py # Auth, logging, validation
│   │   └── models.py     # Request/response models
│   ├── workflow/         # LangGraph orchestration
│   │   ├── graph.py      # Workflow graph definition
│   │   ├── nodes.py      # Node implementations
│   │   ├── state.py      # State management
│   │   └── run.py        # Execution runner
│   ├── vlm/              # VLM integration
│   │   ├── client.py     # Unified VLM client
│   │   ├── novita.py     # Novita AI client
│   │   └── fastvlm.py    # FastVLM client
│   ├── db_clients/       # Data layer
│   │   ├── supabase_client.py
│   │   ├── redis_client.py
│   │   └── vector_store.py
│   ├── monitoring/       # Observability
│   │   ├── alerts.py     # Alert management
│   │   └── metrics.py    # Prometheus metrics
│   ├── security/         # Security utilities
│   │   ├── auth.py       # JWT & API keys
│   │   └── pii_masking.py
│   └── config.py         # Configuration
├── config/
│   ├── prometheus.yml    # Prometheus config
│   ├── alerts.yml        # Alert rules
│   ├── grafana-dashboard.json
│   └── supabase_schema.sql
├── scripts/
│   ├── setup.sh          # Initial setup
│   ├── run_all.sh        # Start all services
│   └── test_workflow.sh  # Test workflows
├── tests/                # Test suite
├── docker-compose.yml    # Docker orchestration
├── Dockerfile            # Container definition
├── requirements.txt      # Python dependencies
└── README.md
```

## 🚢 Deployment

### Railway

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

### Environment Variables (Railway)
Set in Railway dashboard:
- `NOVITA_API_KEY`
- `SUPABASE_URL`
- `SUPABASE_KEY`
- `JWT_SECRET_KEY`
- `REDIS_URL` (use Railway Redis addon)

### Docker Production

```bash
docker build -t arbitek-bot .
docker run -p 8000:8000 --env-file .env arbitek-bot
```

## 🐛 Troubleshooting

### API won't start
- Check `.env` file exists and has required variables
- Verify Redis is running: `redis-cli ping`
- Check logs: `docker-compose logs api`

### Workflow fails
- Verify Supabase connection: Check health endpoint
- Check Redis state: `redis-cli keys "workflow:*"`
- Review logs for specific node errors

### VLM errors
- Verify Novita API key is valid
- Check API quota/rate limits
- For FastVLM: Ensure model is properly installed

## 📚 Documentation

- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc
- **LangGraph**: https://github.com/langchain-ai/langgraph
- **Supabase**: https://supabase.com/docs
- **FastVLM**: https://github.com/apple/ml-fastvlm

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **LangGraph** for workflow orchestration
- **Apple** for FastVLM
- **Novita AI** for VLM API
- **Supabase** for database infrastructure
- **FastAPI** for the web framework

## 📞 Support

- Issues: GitHub Issues
- Discussions: GitHub Discussions
- Email: support@arbitek.ai

---

**Built with ❤️ using LangGraph, FastAPI, and modern AI infrastructure**
