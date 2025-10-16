#!/bin/bash
# Start everything: Docker services + API server

set -e

cd /home/nicksonkipkogei/Bot/arbitek-bot

echo "🚀 Starting Arbitek Bot - Complete System"
echo "================================================"

# Start Docker services
echo "🐳 Starting Docker services (Redis, ChromaDB, Prometheus, Grafana)..."
sudo docker-compose -f docker-compose.simple.yml up -d

echo "⏳ Waiting for services to initialize..."
sleep 5

# Check Docker services
echo ""
echo "📊 Docker Services Status:"
sudo docker ps --format "table {{.Names}}\t{{.Status}}"

echo ""
echo "================================================"
echo "✅ Docker services started!"
echo ""
echo "🔗 Service URLs:"
echo "   Redis:      localhost:6379"
echo "   ChromaDB:   http://localhost:8001"
echo "   Prometheus: http://localhost:9090"
echo "   Grafana:    http://localhost:3000 (admin/admin)"
echo ""
echo "================================================"
echo "🚀 Starting FastAPI Server..."
echo ""

# Activate venv and start API
source venv/bin/activate
export PYTHONPATH=/home/nicksonkipkogei/Bot/arbitek-bot

echo "✅ Starting API on http://localhost:8000"
echo ""
echo "📖 API Documentation: http://localhost:8000/docs"
echo "🔍 Health Check: http://localhost:8000/api/v1/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================================"
echo ""

# Start uvicorn
uvicorn arbitek.api.app:app --host 0.0.0.0 --port 8000 --reload
