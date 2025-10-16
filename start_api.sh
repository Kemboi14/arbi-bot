#!/bin/bash
# Start Arbitek Bot API Server

set -e

cd /home/nicksonkipkogei/Bot/arbitek-bot

echo "🚀 Starting Arbitek Bot API Server..."
echo "================================================"

# Activate virtual environment
source venv/bin/activate

# Set Python path
export PYTHONPATH=/home/nicksonkipkogei/Bot/arbitek-bot

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

echo "✅ Environment configured"
echo "✅ Starting FastAPI server on http://localhost:8000"
echo ""
echo "📖 API Documentation: http://localhost:8000/docs"
echo "🔍 Health Check: http://localhost:8000/api/v1/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================================"
echo ""

# Start uvicorn
uvicorn arbitek.api.app:app --host 0.0.0.0 --port 8000 --reload
