#!/bin/bash
# Arbitek Bot - System Status Check Script

cd /home/nicksonkipkogei/Bot/arbitek-bot

echo "🔍 Arbitek Bot System Status"
echo "=========================================="
echo ""

# Check API
echo "📡 API Server (port 8000):"
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "   ✅ Running"
    curl -s http://localhost:8000/api/v1/health | head -3
else
    echo "   ❌ Not responding"
fi

echo ""
echo "🐳 Docker Services:"
docker ps --format "   {{.Names}}: {{.Status}}" 2>/dev/null || echo "   ❌ Docker not available"

echo ""
echo "🔗 Service Health Checks:"

# Check Prometheus
if curl -s http://localhost:9090/-/healthy > /dev/null 2>&1; then
    echo "   ✅ Prometheus (http://localhost:9090)"
else
    echo "   ❌ Prometheus not responding"
fi

# Check Grafana
if curl -s http://localhost:3000/api/health > /dev/null 2>&1; then
    echo "   ✅ Grafana (http://localhost:3000)"
else
    echo "   ❌ Grafana not responding"
fi

# Check ChromaDB
if curl -s http://localhost:8001/api/v1/heartbeat > /dev/null 2>&1; then
    echo "   ✅ ChromaDB (http://localhost:8001)"
else
    echo "   ❌ ChromaDB not responding"
fi

# Check Redis
if docker exec arbitek-redis redis-cli ping > /dev/null 2>&1; then
    echo "   ✅ Redis (localhost:6379)"
else
    echo "   ❌ Redis not responding"
fi

echo ""
echo "=========================================="
echo ""
echo "📝 Quick Commands:"
echo "   • View API logs:    tail -f api.log"
echo "   • View Docker logs: docker-compose -f docker-compose.simple.yml logs -f"
echo "   • Stop system:      ./stop_system.sh"
echo "   • Restart system:   ./stop_system.sh && ./start_system.sh"
echo ""
