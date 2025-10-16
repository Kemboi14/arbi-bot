#!/bin/bash
# Start Docker services for Arbitek Bot

set -e

echo "🐳 Starting Arbitek Bot Docker Services..."
echo "================================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first:"
    echo "   sudo systemctl start docker"
    echo "   OR"
    echo "   sudo service docker start"
    exit 1
fi

echo "✅ Docker is running"

# Start services
echo "🚀 Starting services (Redis, ChromaDB, Prometheus, Grafana)..."
docker-compose -f docker-compose.simple.yml up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 5

# Check service status
echo ""
echo "📊 Service Status:"
echo "================================================"
docker-compose -f docker-compose.simple.yml ps

echo ""
echo "✅ Services Started Successfully!"
echo ""
echo "🔗 Access Points:"
echo "================================================"
echo "  Redis:      localhost:6379"
echo "  ChromaDB:   http://localhost:8001"
echo "  Prometheus: http://localhost:9090"
echo "  Grafana:    http://localhost:3000 (admin/admin)"
echo ""
echo "📝 Useful Commands:"
echo "================================================"
echo "  View logs:        docker-compose -f docker-compose.simple.yml logs -f"
echo "  Stop services:    docker-compose -f docker-compose.simple.yml down"
echo "  Restart services: docker-compose -f docker-compose.simple.yml restart"
echo ""
echo "🚀 Now start your API with: ./start_api.sh"
echo ""
