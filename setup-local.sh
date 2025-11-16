#!/bin/bash

# AutoContent Local Setup Script
# This script sets up the development environment for local development

set -e  # Exit on error

echo "🚀 AutoContent Local Setup Script"
echo "===================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Print colored message
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_info() {
    echo -e "ℹ $1"
}

# Step 1: Check prerequisites
echo "📋 Step 1: Checking Prerequisites..."
echo ""

if command_exists python3; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python detected: $PYTHON_VERSION"
else
    print_error "Python 3.11+ is required but not found"
    echo "Install from: https://www.python.org/downloads/"
    exit 1
fi

if command_exists node; then
    NODE_VERSION=$(node --version)
    print_success "Node.js detected: $NODE_VERSION"
else
    print_error "Node.js 20+ is required but not found"
    echo "Install from: https://nodejs.org/"
    exit 1
fi

if command_exists psql; then
    POSTGRES_VERSION=$(psql --version | cut -d' ' -f3)
    print_success "PostgreSQL detected: $POSTGRES_VERSION"
else
    print_error "PostgreSQL 15+ is required but not found"
    echo "Install from: https://www.postgresql.org/download/"
    exit 1
fi

if command_exists redis-cli; then
    print_success "Redis detected"
else
    print_warning "Redis not found. You'll need to install it separately."
    echo "Mac: brew install redis"
    echo "Linux: sudo apt-get install redis-server"
fi

echo ""

# Step 2: Database Setup
echo "📊 Step 2: Setting Up Database..."
echo ""

# Check if database exists
if psql -lqt | cut -d \| -f 1 | grep -qw autocontent; then
    print_warning "Database 'autocontent' already exists"
    read -p "Do you want to drop and recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        dropdb autocontent 2>/dev/null || true
        createdb autocontent
        print_success "Database recreated"
    fi
else
    createdb autocontent
    print_success "Database 'autocontent' created"
fi

echo ""

# Step 3: Backend Setup
echo "🐍 Step 3: Setting Up Backend..."
echo ""

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
print_success "Pip upgraded"

# Install dependencies
print_info "Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt > /dev/null 2>&1
print_success "Python dependencies installed"

# Copy environment file
if [ ! -f ".env" ]; then
    cp .env.example .env
    print_success "Environment file created: backend/.env"
    print_warning "IMPORTANT: Edit backend/.env and add your API keys!"
else
    print_warning "Environment file already exists: backend/.env"
fi

cd ..
echo ""

# Step 4: Frontend Setup
echo "⚛️  Step 4: Setting Up Frontend..."
echo ""

cd frontend

# Install dependencies
if [ ! -d "node_modules" ]; then
    print_info "Installing Node.js dependencies (this may take a few minutes)..."
    npm install > /dev/null 2>&1
    print_success "Node.js dependencies installed"
else
    print_warning "Node modules already exist, skipping installation"
fi

# Copy environment file
if [ ! -f ".env.local" ]; then
    cp .env.local.example .env.local
    print_success "Environment file created: frontend/.env.local"
else
    print_warning "Environment file already exists: frontend/.env.local"
fi

cd ..
echo ""

# Step 5: Create necessary directories
echo "📁 Step 5: Creating Directories..."
echo ""

mkdir -p uploads/excel
mkdir -p uploads/images
mkdir -p uploads/templates
mkdir -p output/blogs
mkdir -p output/instagram
mkdir -p templates/instagram
mkdir -p templates/blog

print_success "Directories created"
echo ""

# Step 6: Start Redis (if available)
echo "🔴 Step 6: Checking Redis..."
echo ""

if command_exists redis-cli; then
    if redis-cli ping > /dev/null 2>&1; then
        print_success "Redis is already running"
    else
        print_info "Starting Redis..."
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            brew services start redis > /dev/null 2>&1 || redis-server --daemonize yes
        else
            # Linux
            sudo systemctl start redis > /dev/null 2>&1 || redis-server --daemonize yes
        fi
        sleep 2
        if redis-cli ping > /dev/null 2>&1; then
            print_success "Redis started"
        else
            print_warning "Could not start Redis. You'll need to start it manually."
        fi
    fi
else
    print_warning "Redis not installed. Install it before running the application."
fi

echo ""

# Final instructions
echo "✅ Setup Complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
print_warning "NEXT STEPS:"
echo ""
echo "1. Configure API Keys:"
echo "   Edit backend/.env and add:"
echo "   - OPENAI_API_KEY=sk-your-key-here"
echo "   - GOOGLE_API_KEY=your-gemini-key-here"
echo ""
echo "2. Start the application:"
echo "   ./start-local.sh"
echo ""
echo "3. Access the application:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000/docs"
echo "   - Flower: http://localhost:5555"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
print_info "For more information, see DEVELOPMENT.md"
echo ""
