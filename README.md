# AutoContent - AI-Powered Content Creation Platform

<img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python">
<img src="https://img.shields.io/badge/FastAPI-0.104+-green.svg" alt="FastAPI">
<img src="https://img.shields.io/badge/Next.js-14+-black.svg" alt="Next.js">
<img src="https://img.shields.io/badge/TypeScript-5+-blue.svg" alt="TypeScript">

AutoContent is a modern, full-stack application that automatically generates high-quality blog posts and Instagram content from product data. Powered by OpenAI GPT-4 and Google's Nano Banana (Gemini) for intelligent content and image generation.

## 🚀 Features

- **Multi-Source Data Import**: Excel files, WooCommerce API, web scraping
- **AI Content Generation**: Blog posts with embedded images
- **Instagram Post Creation**: Beautiful posts with AI-generated captions
- **Smart Image Composition**: Combine product images with templates using AI
- **Template System**: Customizable templates for different content types
- **Background Processing**: Async task queue for long-running operations
- **Real-time Progress**: WebSocket updates during content generation
- **Modern UI**: Beautiful, responsive interface built with Next.js and TailwindCSS

## 🏗️ Architecture

```
┌─────────────────────┐
│  Next.js Frontend   │  TypeScript, React, TailwindCSS
│  (Port 3000)        │
└──────────┬──────────┘
           │ REST API / WebSocket
┌──────────▼──────────┐
│  FastAPI Backend    │  Python, SQLAlchemy
│  (Port 8000)        │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    ▼             ▼
┌─────────┐  ┌─────────┐
│PostgreSQL│  │  Redis  │
│  (5432) │  │  (6379) │
└─────────┘  └─────────┘
```

## 📋 Prerequisites

### For Docker Setup (Recommended)
- Docker & Docker Compose
- OpenAI API Key
- Google Gemini API Key (for Nano Banana)

### For Local Development
- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+
- OpenAI API Key
- Google Gemini API Key (for Nano Banana)

## 🚀 Quick Start

Choose your preferred method:

### Option A: Docker (Recommended for Production)

#### 1. Clone the repository

```bash
git clone <repository-url>
cd AutoContent
```

### 2. Set up environment variables

**Backend** (`backend/.env`):
```bash
cp backend/.env.example backend/.env
# Edit backend/.env and add your API keys
```

**Frontend** (`frontend/.env.local`):
```bash
cp frontend/.env.local.example frontend/.env.local
# Edit if needed (usually defaults work)
```

### 3. Start the application

```bash
# Start all services with Docker Compose
docker-compose up -d

# Or for development with hot-reload
docker-compose -f docker-compose.dev.yml up
```

#### 4. Access the application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Celery Flower**: http://localhost:5555

---

### Option B: Local Development (For Development)

Perfect for active development with faster restarts and easier debugging.

#### Linux/Mac

```bash
# 1. Run setup (only once)
chmod +x setup-local.sh start-local.sh stop-local.sh
./setup-local.sh

# 2. Edit backend/.env and add your API keys
nano backend/.env

# 3. Start all services
./start-local.sh

# 4. To stop services
./stop-local.sh
```

#### Windows

```batch
# 1. Run setup (only once)
setup-local.bat

# 2. Edit backend\.env and add your API keys

# 3. Start all services
start-local.bat

# 4. To stop services
stop-local.bat
```

**Access Points (same as Docker):**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs
- Celery Flower: http://localhost:5555

**📚 For detailed local development guide, see [DEVELOPMENT.md](DEVELOPMENT.md)**

---

## 🛠️ Development Setup

### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8000

# Start Celery worker (in another terminal)
celery -A app.core.celery_app worker --loglevel=info
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🎨 Project Structure

```
AutoContent/
├── backend/          # FastAPI Python backend
├── frontend/         # Next.js TypeScript frontend
├── templates/        # Content templates
├── docker-compose.yml
└── docs/            # Additional documentation
```

## 🔑 Environment Variables

### Backend (`.env`)

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `SECRET_KEY` | JWT secret key | Yes |
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `GOOGLE_API_KEY` | Google Gemini API key | Yes |
| `WOOCOMMERCE_URL` | WooCommerce store URL | No |
| `WOOCOMMERCE_KEY` | WooCommerce API key | No |
| `WOOCOMMERCE_SECRET` | WooCommerce API secret | No |

### Frontend (`.env.local`)

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | http://localhost:8000 |
| `NEXT_PUBLIC_WS_URL` | WebSocket URL | ws://localhost:8000 |

## 📖 Usage Guide

### 1. Import Products

**From Excel:**
1. Go to **Products → Import**
2. Upload your Excel file (must have columns: name, description, price, image_url)
3. Review imported products

**From WooCommerce:**
1. Go to **Settings → Data Sources**
2. Add WooCommerce credentials
3. Click **Sync Products**

### 2. Generate Content

1. Go to **Generate Content**
2. Select products
3. Choose content type (Blog or Instagram)
4. Review AI suggestions
5. Click **Generate**
6. Wait for generation (progress shown in real-time)

### 3. Manage Content

1. Go to **Content Library**
2. Preview generated content
3. Edit if needed
4. Download or export

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🚢 Deployment

### Using Docker

```bash
# Build and start production containers
docker-compose -f docker-compose.prod.yml up -d
```

### Manual Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed instructions.

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) for details.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- Google for Gemini (Nano Banana) API
- FastAPI framework
- Next.js framework
- shadcn/ui component library

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the [documentation](docs/)
- Contact: support@autocontent.example.com

---

Built with ❤️ using Python, TypeScript, and AI
