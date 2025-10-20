#!/bin/bash
echo "🔍 Checking Prometheus Setup..."
echo "================================"

# Check if Prometheus is running
if pgrep -f prometheus > /dev/null; then
    echo "✅ Prometheus process is running"
else
    echo "❌ Prometheus process not found"
fi

# Check Prometheus health
if curl -s --max-time 3 http://localhost:9090/-/healthy > /dev/null 2>&1; then
    echo "✅ Prometheus health check passed"
else
    echo "❌ Prometheus health check failed"
fi

# Check API metrics
if curl -s --max-time 3 http://localhost:8000/metrics > /dev/null 2>&1; then
    echo "✅ API metrics endpoint accessible"
else
    echo "❌ API metrics endpoint not accessible"
fi

echo ""
echo "📊 Access Points:"
echo "   • Prometheus: http://localhost:9090"
echo "   • Targets: http://localhost:9090/targets"
echo "   • API Metrics: http://localhost:8000/metrics"
echo "   • Swagger Docs: http://localhost:8000/docs"
