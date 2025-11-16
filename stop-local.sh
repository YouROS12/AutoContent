#!/bin/bash

# AutoContent Local Stop Script
# This script stops all running services

echo "🛑 Stopping AutoContent Services..."
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "ℹ $1"
}

# Function to kill process by PID file
kill_by_pid_file() {
    local pid_file=$1
    local service_name=$2

    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            kill -9 "$pid" 2>/dev/null
            print_success "$service_name stopped (PID: $pid)"
        else
            print_info "$service_name was not running"
        fi
        rm -f "$pid_file"
    else
        print_info "No PID file for $service_name"
    fi
}

# Stop services by PID files
if [ -d "logs" ]; then
    kill_by_pid_file "logs/backend.pid" "Backend"
    kill_by_pid_file "logs/celery.pid" "Celery Worker"
    kill_by_pid_file "logs/flower.pid" "Flower"
    kill_by_pid_file "logs/frontend.pid" "Frontend"
else
    print_info "No logs directory found"
fi

# Also kill by port (as backup)
print_info "Checking ports..."

# Kill process on port 8000 (backend)
if lsof -ti:8000 > /dev/null 2>&1; then
    lsof -ti:8000 | xargs kill -9 2>/dev/null
    print_success "Stopped process on port 8000"
fi

# Kill process on port 3000 (frontend)
if lsof -ti:3000 > /dev/null 2>&1; then
    lsof -ti:3000 | xargs kill -9 2>/dev/null
    print_success "Stopped process on port 3000"
fi

# Kill process on port 5555 (flower)
if lsof -ti:5555 > /dev/null 2>&1; then
    lsof -ti:5555 | xargs kill -9 2>/dev/null
    print_success "Stopped process on port 5555"
fi

# Kill any remaining celery processes
pkill -9 -f "celery.*app.core.celery_app" 2>/dev/null && print_success "Stopped remaining Celery processes"

# Kill any remaining uvicorn processes
pkill -9 -f "uvicorn app.main:app" 2>/dev/null && print_success "Stopped remaining Uvicorn processes"

echo ""
print_success "All AutoContent services stopped"
echo ""
print_info "To start again, run: ./start-local.sh"
echo ""
