# Local Development Guide

Run AutoContent locally without Docker for faster development and debugging.

## 📋 Prerequisites

### Required Software

- **Python 3.11+** ([Download](https://www.python.org/downloads/))
- **Node.js 20+** ([Download](https://nodejs.org/))
- **PostgreSQL 15+** ([Download](https://www.postgresql.org/download/))
- **Redis 7+** ([Download](https://redis.io/download))
- **Git**

### Verify Installations

```bash
python --version  # Should be 3.11+
node --version    # Should be 20+
psql --version    # Should be 15+
redis-cli --version  # Should be 7+
```

## 🚀 Quick Start (Using Scripts)

### Linux/Mac

```bash
# 1. Make scripts executable
chmod +x setup-local.sh start-local.sh stop-local.sh

# 2. Run initial setup (only once)
./setup-local.sh

# 3. Start all services
./start-local.sh

# 4. To stop services
./stop-local.sh
```

### Windows

```batch
# Use PowerShell or WSL
# Or follow manual setup below
```

## 🔧 Manual Setup (Step by Step)

### 1. Database Setup

**Create PostgreSQL Database:**

```bash
# Start PostgreSQL (if not running)
# Mac: brew services start postgresql
# Linux: sudo systemctl start postgresql
# Windows: Start from Services

# Create database
createdb autocontent

# Or using psql:
psql -U postgres
CREATE DATABASE autocontent;
\q
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env and configure
nano .env  # or use your preferred editor
```

**Configure backend/.env:**

```bash
# Database
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/autocontent

# Redis
REDIS_URL=redis://localhost:6379/0

# API Keys (REQUIRED)
OPENAI_API_KEY=sk-your-openai-key
GOOGLE_API_KEY=your-google-gemini-key

# Optional
WOOCOMMERCE_URL=
WOOCOMMERCE_CONSUMER_KEY=
WOOCOMMERCE_CONSUMER_SECRET=
```

**Test Backend:**

```bash
# From backend directory with venv activated
uvicorn app.main:app --reload --port 8000

# In browser, visit: http://localhost:8000/docs
```

### 3. Frontend Setup

```bash
# Navigate to frontend (in a new terminal)
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Edit .env.local (usually defaults work)
nano .env.local
```

**Configure frontend/.env.local:**

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

**Test Frontend:**

```bash
# From frontend directory
npm run dev

# In browser, visit: http://localhost:3000
```

### 4. Redis Setup

**Start Redis:**

```bash
# Mac:
brew services start redis

# Linux:
sudo systemctl start redis

# Windows:
# Download from: https://github.com/microsoftarchive/redis/releases
# Run redis-server.exe

# Or run in terminal:
redis-server
```

**Verify Redis:**

```bash
redis-cli ping
# Should return: PONG
```

### 5. Celery Worker Setup

**Start Celery Worker:**

```bash
# Navigate to backend
cd backend

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Start worker
celery -A app.core.celery_app worker --loglevel=info

# Optional: Start Flower for monitoring (in another terminal)
celery -A app.core.celery_app flower --port=5555
```

## 🎯 Running All Services

You need **4 terminal windows/tabs**:

### Terminal 1: Backend API

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### Terminal 2: Frontend

```bash
cd frontend
npm run dev
```

### Terminal 3: Celery Worker

```bash
cd backend
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

### Terminal 4: Celery Flower (Optional)

```bash
cd backend
source venv/bin/activate
celery -A app.core.celery_app flower --port=5555
```

## 📦 Access Points

Once all services are running:

- **Frontend App**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Celery Flower**: http://localhost:5555

## 🧪 Testing the Setup

### Test Database Connection

```bash
cd backend
source venv/bin/activate
python -c "from app.core.database import engine; import asyncio; asyncio.run(engine.connect())"
```

### Test API

```bash
curl http://localhost:8000/health
# Should return: {"status":"healthy","service":"autocontent-api"}
```

### Test Redis

```bash
redis-cli ping
# Should return: PONG
```

### Test Frontend

Visit http://localhost:3000 in your browser

## 🛠️ Development Tools

### Backend Hot Reload

The `--reload` flag enables automatic restart on code changes:

```bash
uvicorn app.main:app --reload
```

### Frontend Hot Reload

Next.js has built-in hot reload:

```bash
npm run dev
```

### Database Migrations (When needed)

```bash
cd backend
source venv/bin/activate

# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### View Logs

All services log to stdout. Check terminal windows for logs.

For more detailed logs, set in backend/.env:

```bash
LOG_LEVEL=DEBUG
```

## 🐛 Troubleshooting

### Backend won't start

**Issue**: `ModuleNotFoundError`

```bash
# Reinstall dependencies
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

**Issue**: Database connection error

```bash
# Check PostgreSQL is running
pg_isready

# Check DATABASE_URL in .env
# Make sure user/password/database are correct
```

### Frontend won't start

**Issue**: Module not found

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**Issue**: Can't connect to API

```bash
# Check backend is running: http://localhost:8000/health
# Verify NEXT_PUBLIC_API_URL in .env.local
```

### Celery won't process tasks

**Issue**: Celery can't connect to Redis

```bash
# Check Redis is running
redis-cli ping

# Check REDIS_URL in backend/.env
```

### Port already in use

**Issue**: Port 8000 or 3000 already in use

```bash
# Find process using port
# Mac/Linux:
lsof -i :8000
lsof -i :3000

# Kill process
kill -9 <PID>

# Or use different ports:
uvicorn app.main:app --port 8001
npm run dev -- --port 3001
```

## 📝 Common Tasks

### Add Python Package

```bash
cd backend
source venv/bin/activate
pip install package-name
pip freeze > requirements.txt
```

### Add NPM Package

```bash
cd frontend
npm install package-name
```

### Clear Redis Cache

```bash
redis-cli FLUSHALL
```

### Reset Database

```bash
# Drop and recreate
dropdb autocontent
createdb autocontent

# Restart backend to recreate tables
```

### View Celery Tasks

```bash
# In Python shell
cd backend
source venv/bin/activate
python
>>> from app.core.celery_app import celery_app
>>> i = celery_app.control.inspect()
>>> i.active()
>>> i.scheduled()
```

## 🔄 Updating Dependencies

### Backend

```bash
cd backend
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

### Frontend

```bash
cd frontend
npm update
```

## 💾 Database Management

### Backup Database

```bash
pg_dump autocontent > backup.sql
```

### Restore Database

```bash
psql autocontent < backup.sql
```

### View Database

```bash
psql autocontent

# List tables
\dt

# View products
SELECT * FROM products;

# Exit
\q
```

## 🚀 Performance Tips

### Backend

- Use `--workers 4` for production (not in dev)
- Enable caching in Redis
- Use database connection pooling

### Frontend

- Use `npm run build` for production build
- Enable Next.js image optimization
- Use React Query caching effectively

### Database

- Create indexes on frequently queried fields
- Use database query optimization
- Enable PostgreSQL query logging for slow queries

## 📚 Additional Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Next.js Docs**: https://nextjs.org/docs
- **Celery Docs**: https://docs.celeryq.dev/
- **PostgreSQL Docs**: https://www.postgresql.org/docs/

## 🎓 Development Workflow

1. **Start services** using `start-local.sh` or manually
2. **Make code changes**
3. **Test changes** (auto-reload enabled)
4. **Commit changes** to git
5. **Stop services** using `stop-local.sh` or Ctrl+C

## 🔒 Security Notes

For local development:
- Never commit `.env` files
- Use strong database passwords
- Keep API keys secure
- Don't expose services to internet

Happy coding! 🚀
