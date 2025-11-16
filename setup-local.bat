@echo off
REM AutoContent Local Setup Script for Windows
REM This script sets up the development environment

echo ================================
echo AutoContent Local Setup (Windows)
echo ================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.11+ is required but not found
    echo Install from: https://www.python.org/downloads/
    exit /b 1
)
echo [OK] Python detected

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js 20+ is required but not found
    echo Install from: https://nodejs.org/
    exit /b 1
)
echo [OK] Node.js detected

REM Check PostgreSQL
psql --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] PostgreSQL not found in PATH
    echo Install from: https://www.postgresql.org/download/
)
echo [OK] PostgreSQL detected

echo.
echo Setting up Backend...
echo.

cd backend

REM Create virtual environment
if not exist "venv" (
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [WARNING] Virtual environment already exists
)

REM Activate virtual environment and install dependencies
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo [OK] Python dependencies installed

REM Copy environment file
if not exist ".env" (
    copy .env.example .env
    echo [OK] Environment file created: backend\.env
    echo.
    echo [IMPORTANT] Edit backend\.env and add your API keys!
    echo.
) else (
    echo [WARNING] Environment file already exists: backend\.env
)

cd ..

echo.
echo Setting up Frontend...
echo.

cd frontend

REM Install dependencies
if not exist "node_modules" (
    call npm install
    echo [OK] Node.js dependencies installed
) else (
    echo [WARNING] Node modules already exist
)

REM Copy environment file
if not exist ".env.local" (
    copy .env.local.example .env.local
    echo [OK] Environment file created: frontend\.env.local
) else (
    echo [WARNING] Environment file already exists: frontend\.env.local
)

cd ..

echo.
echo Creating directories...
echo.

mkdir uploads\excel 2>nul
mkdir uploads\images 2>nul
mkdir uploads\templates 2>nul
mkdir output\blogs 2>nul
mkdir output\instagram 2>nul
mkdir templates\instagram 2>nul
mkdir templates\blog 2>nul
mkdir logs 2>nul

echo [OK] Directories created

echo.
echo ================================
echo Setup Complete!
echo ================================
echo.
echo NEXT STEPS:
echo.
echo 1. Configure API Keys:
echo    Edit backend\.env and add:
echo    - OPENAI_API_KEY=sk-your-key-here
echo    - GOOGLE_API_KEY=your-gemini-key-here
echo.
echo 2. Start PostgreSQL and Redis
echo.
echo 3. Create database:
echo    psql -U postgres -c "CREATE DATABASE autocontent;"
echo.
echo 4. Start services:
echo    start-local.bat
echo.
echo For more information, see DEVELOPMENT.md
echo.

pause
