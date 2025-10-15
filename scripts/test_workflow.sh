#!/bin/bash
# Test workflow execution script

set -e

echo "🧪 Testing Arbitek Bot Workflow"
echo "================================"

# Check if API is running
if ! curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "❌ API is not running. Start it with: ./scripts/run_all.sh"
    exit 1
fi

echo "✅ API is running"
echo ""

# Test 1: Submit a low-risk task
echo "📝 Test 1: Low-risk transaction"
response=$(curl -s -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {
      "amount": 500,
      "type": "purchase",
      "user_id": "test_user_001"
    },
    "user_id": "test_user_001"
  }')

task_id=$(echo $response | jq -r '.task_id')
echo "✅ Task submitted: $task_id"
echo ""

# Wait for processing
echo "⏳ Waiting for workflow to complete..."
sleep 5

# Check task status
echo "📊 Checking task status..."
status_response=$(curl -s http://localhost:8000/api/v1/tasks/$task_id)
echo $status_response | jq '.'
echo ""

# Test 2: Submit a high-risk task
echo "📝 Test 2: High-risk transaction"
response=$(curl -s -X POST http://localhost:8000/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "validate_transaction",
    "input_data": {
      "amount": 50000,
      "type": "wire_transfer",
      "user_id": "test_user_002"
    },
    "user_id": "test_user_002"
  }')

task_id=$(echo $response | jq -r '.task_id')
echo "✅ Task submitted: $task_id"
echo ""

# Wait for processing
echo "⏳ Waiting for workflow to complete..."
sleep 5

# Check task status
echo "📊 Checking task status..."
status_response=$(curl -s http://localhost:8000/api/v1/tasks/$task_id)
echo $status_response | jq '.'
echo ""

# Check metrics
echo "📈 Checking system metrics..."
metrics_response=$(curl -s http://localhost:8000/api/v1/metrics)
echo $metrics_response | jq '.'
echo ""

echo "================================"
echo "✨ Workflow tests complete!"
echo ""
echo "🔍 View dashboards:"
echo "  • Prometheus: http://localhost:9090"
echo "  • Grafana:    http://localhost:3000"
echo ""
