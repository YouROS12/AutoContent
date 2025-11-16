#!/bin/bash

# AutoContent Local Start Script
# This script starts all services for local development

set -e  # Exit on error

echo "🚀 Starting AutoContent Services..."
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

# Check if setup was run
if [ ! -f "backend/.env" ]; then
    print_error "Setup not complete. Run ./setup-local.sh first"
    exit 1
fi

# Check if Redis is running
if ! redis-cli ping > /dev/null 2>&1; then
    print_error "Redis is not running. Please start Redis first."
    echo "Mac: brew services start redis"
    echo "Linux: sudo systemctl start redis"
    echo "Manual: redis-server"
    exit 1
fi

print_success "Redis is running"

# Create log directory
mkdir -p logs

# Kill any existing processes on our ports
print_info "Checking for processes on ports..."

# Kill process on port 8000 (backend)
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Kill process on port 3000 (frontend)
lsof -ti:3000 | xargs kill -9 2>/dev/null || true

# Kill process on port 5555 (flower)
lsof -ti:5555 | xargs kill -9 2>/dev/null || true

sleep 1

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
print_info "Starting services in background..."
echo ""

# Start Backend
print_info "Starting Backend API on http://localhost:8000..."
cd backend
source venv/bin/activate
nohup uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > ../logs/backend.pid
cd ..
print_success "Backend started (PID: $BACKEND_PID)"

# Start Celery Worker
print_info "Starting Celery Worker..."
cd backend
nohup celery -A app.core.celery_app worker --loglevel=info > ../logs/celery.log 2>&1 &
CELERY_PID=$!
echo $CELERY_PID > ../logs/celery.pid
cd ..
print_success "Celery Worker started (PID: $CELERY_PID)"

# Start Flower
print_info "Starting Flower on http://localhost:5555..."
cd backend
nohup celery -A app.core.celery_app flower --port=5555 > ../logs/flower.log 2>&1 &
FLOWER_PID=$!
echo $FLOWER_PID > ../logs/flower.pid
cd ..
print_success "Flower started (PID: $FLOWER_PID)"

# Start Frontend
print_info "Starting Frontend on http://localhost:3000..."
cd frontend
nohup npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > ../logs/frontend.pid
cd ..
print_success "Frontend started (PID: $FRONTEND_PID)"

# Wait for services to start
print_info "Waiting for services to initialize..."
sleep 5

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if services are running
BACKEND_RUNNING=false
FRONTEND_RUNNING=false

# Check backend
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    print_success "Backend API is running"
    BACKEND_RUNNING=true
else
    print_error "Backend API failed to start (check logs/backend.log)"
fi

# Check frontend (may take longer to start)
print_info "Waiting for frontend to start (may take 10-20 seconds)..."
for i in {1..30}; do
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        print_success "Frontend is running"
        FRONTEND_RUNNING=true
        break
    fi
    sleep 1
done

if [ "$FRONTEND_RUNNING" = false ]; then
    print_error "Frontend failed to start (check logs/frontend.log)"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✅ AutoContent is running!"
echo ""
echo "Access Points:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🌐 Frontend:    http://localhost:3000"
echo "  🔌 Backend API: http://localhost:8000"
echo "  📚 API Docs:    http://localhost:8000/docs"
echo "  🌸 Flower:      http://localhost:5555"
echo ""
echo "Service PIDs:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Backend:  $BACKEND_PID"
echo "  Celery:   $CELERY_PID"
echo "  Flower:   $FLOWER_PID"
echo "  Frontend: $FRONTEND_PID"
echo ""
echo "Logs:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Backend:  tail -f logs/backend.log"
echo "  Celery:   tail -f logs/celery.log"
echo "  Flower:   tail -f logs/flower.log"
echo "  Frontend: tail -f logs/frontend.log"
echo ""
echo "To Stop Services:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ./stop-local.sh"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
