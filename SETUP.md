# AutoContent Setup Guide

Complete guide to get your AutoContent application up and running.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Docker & Docker Compose** (v20.10 or higher)
- **Git**
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))

## 🚀 Quick Start (Recommended)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd AutoContent
```

### 2. Set Up Environment Variables

**Backend Configuration:**

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and add your API keys:

```bash
# Required: Add your API keys
OPENAI_API_KEY=sk-your-openai-api-key-here
GOOGLE_API_KEY=your-google-gemini-api-key-here

# Optional: WooCommerce (if you plan to use it)
WOOCOMMERCE_URL=https://your-store.com
WOOCOMMERCE_CONSUMER_KEY=ck_your_key
WOOCOMMERCE_CONSUMER_SECRET=cs_your_secret
```

**Frontend Configuration:**

```bash
cd ../frontend
cp .env.local.example .env.local
```

The frontend env file usually doesn't need changes for local development.

### 3. Start the Application with Docker

From the root directory:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Celery Flower (Task Monitor)**: http://localhost:5555

### 5. Test the Application

1. Visit http://localhost:3000
2. Navigate to the Dashboard
3. Import some products (Products → Import → Upload Excel)
4. Generate content (Generate → Select products → Create content)

## 🛠️ Manual Setup (Without Docker)

### Backend Setup

1. **Create Virtual Environment:**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install Dependencies:**

```bash
pip install -r requirements.txt
```

3. **Set Up Database:**

```bash
# Install PostgreSQL and create database
createdb autocontent

# Update DATABASE_URL in .env
DATABASE_URL=postgresql://your_user:your_pass@localhost:5432/autocontent
```

4. **Run Migrations:**

```bash
# The app will auto-create tables on startup
# Or use Alembic for migrations:
alembic upgrade head
```

5. **Start Redis:**

```bash
# Install and start Redis
redis-server
```

6. **Start Backend Server:**

```bash
uvicorn app.main:app --reload --port 8000
```

7. **Start Celery Worker (in another terminal):**

```bash
cd backend
source venv/bin/activate
celery -A app.core.celery_app worker --loglevel=info
```

8. **Start Flower (optional, for task monitoring):**

```bash
celery -A app.core.celery_app flower --port=5555
```

### Frontend Setup

1. **Install Dependencies:**

```bash
cd frontend
npm install
```

2. **Start Development Server:**

```bash
npm run dev
```

3. **Access Frontend:** http://localhost:3000

## 📊 Sample Excel Format for Product Import

Create an Excel file with these columns:

| name | description | price | category | brand | image_url |
|------|-------------|-------|----------|-------|-----------|
| Product A | Description here | 29.99 | Electronics | BrandX | https://example.com/image.jpg |
| Product B | Another description | 49.99 | Fashion | BrandY | https://example.com/image2.jpg |

**Required columns:**
- `name` (required)

**Optional columns:**
- `description`
- `price`
- `category`
- `brand`
- `sku`
- `image_url`

## 🎨 Template Setup

1. Create a `templates` directory in the root
2. Add your Instagram templates as PNG/JPG files
3. Upload them via the Dashboard → Templates page

**Recommended Instagram template size:** 1080x1080px

## 🔧 Configuration Options

### Backend Settings (backend/.env)

```bash
# Application
APP_NAME=AutoContent
DEBUG=True
SECRET_KEY=your-secret-key

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/autocontent

# Redis
REDIS_URL=redis://localhost:6379/0

# AI Models
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_MAX_TOKENS=4000
GEMINI_MODEL=gemini-2-5-flash-image

# File Upload
MAX_UPLOAD_SIZE=10485760  # 10MB
```

### Frontend Settings (frontend/.env.local)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## 🧪 Testing

### Test Backend API

```bash
# Using curl
curl http://localhost:8000/health

# Should return: {"status":"healthy","service":"autocontent-api"}
```

### Test Product Import

```bash
# Upload a test Excel file
curl -X POST http://localhost:8000/api/v1/products/import/excel \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/products.xlsx"
```

### View API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## 🐛 Troubleshooting

### Issue: Docker containers won't start

**Solution:**
```bash
# Stop all containers
docker-compose down

# Remove volumes and restart
docker-compose down -v
docker-compose up -d
```

### Issue: Backend can't connect to database

**Solution:**
- Check PostgreSQL is running: `docker-compose ps`
- Verify DATABASE_URL in backend/.env
- Check logs: `docker-compose logs postgres`

### Issue: Celery worker not processing tasks

**Solution:**
- Check Redis is running: `docker-compose ps redis`
- Check Celery logs: `docker-compose logs celery_worker`
- Restart worker: `docker-compose restart celery_worker`

### Issue: API keys not working

**Solution:**
- Verify API keys are correct in backend/.env
- Restart backend: `docker-compose restart backend`
- Check logs for specific error: `docker-compose logs backend`

### Issue: Frontend can't connect to backend

**Solution:**
- Verify backend is running: http://localhost:8000/health
- Check NEXT_PUBLIC_API_URL in frontend/.env.local
- Clear browser cache and restart frontend

### Issue: Images not generating

**Solution:**
- Verify GOOGLE_API_KEY is set correctly
- Check Gemini API quota: https://console.cloud.google.com/
- Review Celery worker logs: `docker-compose logs celery_worker`

## 📚 Next Steps

1. **Import Products:**
   - Upload Excel file with products
   - Or set up WooCommerce integration

2. **Create Templates:**
   - Design Instagram templates
   - Upload via Templates page

3. **Generate Content:**
   - Select products
   - Choose content type (Blog/Instagram)
   - Generate and preview

4. **Customize:**
   - Adjust AI prompts in backend/app/services/
   - Modify templates in frontend/src/
   - Add new features as needed

## 🔒 Production Deployment

Before deploying to production:

1. **Change secret keys** in backend/.env
2. **Set DEBUG=False**
3. **Use production database** (not SQLite)
4. **Enable HTTPS**
5. **Set up proper CORS origins**
6. **Use environment-specific .env files**
7. **Set up monitoring** (Sentry, etc.)
8. **Configure backups** for database

## 📞 Support

- **Documentation**: Check README.md
- **API Docs**: http://localhost:8000/docs
- **Issues**: Open an issue on GitHub

## 🎉 You're Ready!

Your AutoContent application is now running! Start by:

1. Visiting http://localhost:3000
2. Importing some products
3. Generating your first piece of content

Happy content creating! 🚀
