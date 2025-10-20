#!/bin/bash
# Arbitek Bot - Complete Automated System Startup with Prometheus Scraping
# This script automatically fixes Prometheus configuration and ensures proper scraping

set -e

cd /home/nicksonkipkogei/Bot/arbitek-bot

echo "🚀 Starting Arbitek Bot - Complete Automated System"
echo "=================================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from example..."
    cp .env.example .env
    echo "📝 Please edit .env with your credentials and run again."
    exit 1
fi

# Check if venv exists
if [ ! -d venv ]; then
    echo "❌ Virtual environment not found!"
    echo "   Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements-minimal.txt"
    exit 1
fi

# Kill any existing processes
echo "🧹 Cleaning up existing processes..."
pkill -f uvicorn 2>/dev/null || true
sleep 2

# Fix Prometheus configuration permissions
echo "🔧 Fixing Prometheus configuration permissions..."
chmod 644 config/prometheus.yml
sudo chown 65534:65534 config/prometheus.yml 2>/dev/null || echo "⚠️  Could not change ownership (may not be needed)"

# Start Docker services with full configuration (includes API container)
echo ""
echo "🐳 Starting Docker services with full configuration..."
echo "   - Redis (port 6379)"
echo "   - ChromaDB (port 8001)"
echo "   - Prometheus (port 9090) - CONFIGURED TO SCRAPE API"
echo "   - Grafana (port 3000)"
echo "   - Redis Exporter (port 9121)"
echo "   - API (port 8000) - WITH METRICS ENDPOINT"
echo ""

docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for all services to initialize..."
sleep 15

# Check Docker services
echo ""
echo "📊 Docker Services Status:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || echo "   (Docker output not available)"

# Wait a bit more for API to fully start
sleep 10

# Verify API is running
echo ""
echo "🔍 Verifying API health..."
if curl -s -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "✅ API is healthy!"
else
    echo "⚠️  API health check failed - it may still be starting"
fi

# Verify Prometheus can access metrics
echo ""
echo "📊 Checking Prometheus metrics scraping..."
if curl -s -f http://localhost:8000/metrics > /dev/null 2>&1; then
    echo "✅ API metrics endpoint is accessible"
else
    echo "❌ API metrics endpoint not accessible"
fi

# Check Prometheus targets
echo ""
echo "🎯 Checking Prometheus targets..."
if curl -s http://localhost:9090/api/v1/targets | grep -q '"health": "up"'; then
    echo "✅ Prometheus targets are healthy"
else
    echo "⚠️  Prometheus targets status unknown"
fi

echo ""
echo "=========================================="
echo "✨ Arbitek Bot System Started with Prometheus Scraping!"
echo "=========================================="
echo ""
echo "📊 Service URLs:"
echo "   • API:              http://localhost:8000"
echo "   • API Docs:         http://localhost:8000/docs"
echo "   • Health Check:     http://localhost:8000/api/v1/health"
echo "   • API Metrics:      http://localhost:8000/metrics"
echo "   • Prometheus:       http://localhost:9090"
echo "   • Prometheus Targets: http://localhost:9090/targets"
echo "   • Grafana:          http://localhost:3000 (admin/admin)"
echo "   • ChromaDB API:     http://localhost:8001/api/v1"
echo "   • Redis:            localhost:6379"
echo ""
echo "🛑 To stop all services:"
echo "   docker-compose down"
echo ""
echo "💡 Test Prometheus scraping:"
echo "   curl http://localhost:9090/api/v1/targets | jq '.data.activeTargets[] | select(.labels.job==\"arbitek-api\")'"
echo ""
echo "=========================================="
