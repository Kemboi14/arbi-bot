#!/bin/bash
# Arbitek Bot - System Shutdown Script
# Stops all services gracefully

cd /home/nicksonkipkogei/Bot/arbitek-bot

echo "🛑 Stopping Arbitek Bot System"
echo "=========================================="
echo ""

# Stop API server
echo "🔴 Stopping FastAPI server..."
pkill -f uvicorn 2>/dev/null && echo "   ✓ API stopped" || echo "   • API was not running"

# Stop Docker services
echo ""
echo "🐳 Stopping Docker services..."
docker-compose -f docker-compose.simple.yml down

echo ""
echo "=========================================="
echo "✅ All services stopped!"
echo "=========================================="
echo ""
echo "To start again, run: ./start_system.sh"
echo ""
