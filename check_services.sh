#!/bin/bash
# Simple verification script to check if services are running

echo "Checking services..."

# Check API
if curl -s -f --max-time 5 http://localhost:8000/api/v1/health > /dev/null; then
    echo "API: RUNNING"
else
    echo "API: NOT RUNNING"
fi

# Check Prometheus
if curl -s -f --max-time 5 http://localhost:9090/-/healthy > /dev/null; then
    echo "Prometheus: RUNNING"
else
    echo "Prometheus: NOT RUNNING"
fi

# Check metrics endpoint
if curl -s -f --max-time 5 http://localhost:8000/metrics > /dev/null; then
    echo "Metrics endpoint: ACCESSIBLE"
else
    echo "Metrics endpoint: NOT ACCESSIBLE"
fi

# Check Prometheus targets
if curl -s --max-time 5 http://localhost:9090/api/v1/targets 2>/dev/null | grep -q "arbitek-api"; then
    echo "Prometheus scraping: CONFIGURED"
else
    echo "Prometheus scraping: NOT CONFIGURED"
fi
