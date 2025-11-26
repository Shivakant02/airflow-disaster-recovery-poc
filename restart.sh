#!/bin/bash

echo "🔄 Restarting Multi-Client Disaster Recovery System..."
echo "=================================================="
echo ""

# Function to wait for Airflow to be healthy
wait_for_airflow() {
    local url=$1
    local name=$2
    echo "⏳ Waiting for $name to be healthy..."
    for i in {1..30}; do
        if curl -s -u airflow:airflow "$url/api/v1/health" | grep -q "healthy"; then
            echo "✅ $name is healthy!"
            return 0
        fi
        sleep 2
    done
    echo "❌ $name failed to become healthy"
    return 1
}

# Stop everything first
echo "Step 1: Stopping all services..."
echo "-----------------------------------"

# Stop API server
echo "Stopping API server..."
pkill -f "PORT=3001 node" 2>/dev/null && echo "✅ API server stopped" || echo "⚠️  No API server running"

# Stop Client1 (Production)
echo ""
echo "Stopping Client1 (Production Airflow)..."
docker compose -f docker-compose.yaml down

# Stop Client3 (Development)
echo ""
echo "Stopping Client3 (Development Airflow)..."
docker compose -f docker-compose-client3.yaml down

echo ""
echo "=================================================="
echo "✅ All services stopped!"
echo ""
sleep 2

# Start everything
echo "Step 2: Starting all services..."
echo "-----------------------------------"

# Start Client1 (Production)
echo ""
echo "🚀 Starting Client1 (Production Airflow) on port 8080..."
docker compose -f docker-compose.yaml up -d

# Start Client3 (Development)
echo ""
echo "🚀 Starting Client3 (Development Airflow) on port 8082..."
docker compose -f docker-compose-client3.yaml up -d

echo ""
echo "⏳ Waiting for Airflow instances to initialize..."
sleep 5

# Wait for health checks
wait_for_airflow "http://localhost:8080" "Client1 (Production)"
wait_for_airflow "http://localhost:8082" "Client3 (Development)"

# Start API server
echo ""
echo "🚀 Starting Multi-Client API server on port 3001..."
cd "$(dirname "$0")"
PORT=3001 node src/index.js > api-server.log 2>&1 &
API_PID=$!
sleep 3

# Verify API server
if ps -p $API_PID > /dev/null; then
    echo "✅ API server started successfully (PID: $API_PID)"
else
    echo "❌ Failed to start API server"
    exit 1
fi

echo ""
echo "=================================================="
echo "✅ Multi-Client Disaster Recovery System Restarted!"
echo "=================================================="
echo ""
echo "📋 Service Status:"
echo "  🌐 Client1 (Production):  http://localhost:8080 (airflow/airflow)"
echo "  🌐 Client3 (Development): http://localhost:8082 (airflow/airflow)"
echo "  🔌 API Server:            http://localhost:3001"
echo ""
echo "📊 Quick Health Check:"
echo "  curl http://localhost:3001/api/health"
echo ""
echo "📝 API Logs:"
echo "  tail -f api-server.log"
echo ""
echo "🛑 To stop all services:"
echo "  ./stop.sh"
echo "=================================================="
