# 🚀 AutoContent - Quick Start (5 Minutes)

Get AutoContent running in 5 minutes!

## Choose Your Method

### Option A: Docker (Easiest)
- Prerequisites: Docker & Docker Compose
- Best for: Quick testing, production

### Option B: Local Development
- Prerequisites: Python 3.11+, Node.js 20+, PostgreSQL, Redis
- Best for: Active development, debugging
- Guide: See below or [DEVELOPMENT.md](DEVELOPMENT.md)

---

## Docker Quick Start

### Prerequisites

- Docker & Docker Compose installed
- OpenAI API Key
- Google Gemini API Key

### Steps

#### 1. Set Up API Keys (1 minute)

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and add:
```bash
OPENAI_API_KEY=sk-your-key-here
GOOGLE_API_KEY=your-gemini-key-here
```

### 2. Start the Application (2 minutes)

```bash
# From root directory
docker-compose up -d
```

Wait for all services to start (check with `docker-compose ps`)

### 3. Access the Application (30 seconds)

Open your browser:
- **App**: http://localhost:3000
- **API**: http://localhost:8000/docs

### 4. Create Sample Products (1 minute)

Create a file `sample-products.xlsx` with:

| name | description | price |
|------|-------------|-------|
| Wireless Headphones | High-quality Bluetooth headphones | 79.99 |
| Smart Watch | Fitness tracking smartwatch | 199.99 |

Go to http://localhost:3000/dashboard/products and click "Import"

### 5. Generate Content (30 seconds)

1. Click "Generate" on any product
2. Select "Blog Post" or "Instagram"
3. Click "Generate"
4. Wait a few seconds
5. View your AI-generated content!

## That's It! 🎉

You now have:
- ✅ A working AutoContent installation
- ✅ Products imported
- ✅ AI-generated content

---

## Local Development Quick Start

For developers who want to run without Docker:

### Linux/Mac

```bash
# 1. Setup (one time)
./setup-local.sh

# 2. Add API keys to backend/.env
nano backend/.env

# 3. Start services
./start-local.sh

# 4. Access http://localhost:3000
```

### Windows

```batch
# 1. Setup (one time)
setup-local.bat

# 2. Add API keys to backend\.env

# 3. Start services
start-local.bat

# 4. Access http://localhost:3000
```

**See [DEVELOPMENT.md](DEVELOPMENT.md) for detailed instructions.**

---

## Next Steps

- Add more products
- Upload custom templates
- Customize content generation settings
- Set up WooCommerce integration

## Need Help?

- Check `SETUP.md` for detailed instructions
- View API docs at http://localhost:8000/docs
- Check logs: `docker-compose logs -f`

Happy creating! 🚀
