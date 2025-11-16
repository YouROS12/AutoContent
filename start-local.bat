@echo off
REM AutoContent Local Start Script for Windows

echo ================================
echo Starting AutoContent Services
echo ================================
echo.

REM Check if setup was run
if not exist "backend\.env" (
    echo [ERROR] Setup not complete. Run setup-local.bat first
    exit /b 1
)

REM Create logs directory
if not exist "logs" mkdir logs

echo [INFO] Starting Backend API...
cd backend
start /B cmd /c "call venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > ..\logs\backend.log 2>&1"
cd ..
echo [OK] Backend starting on http://localhost:8000

echo.
echo [INFO] Starting Celery Worker...
cd backend
start /B cmd /c "call venv\Scripts\activate.bat && celery -A app.core.celery_app worker --loglevel=info > ..\logs\celery.log 2>&1"
cd ..
echo [OK] Celery Worker starting

echo.
echo [INFO] Starting Flower...
cd backend
start /B cmd /c "call venv\Scripts\activate.bat && celery -A app.core.celery_app flower --port=5555 > ..\logs\flower.log 2>&1"
cd ..
echo [OK] Flower starting on http://localhost:5555

echo.
echo [INFO] Starting Frontend...
cd frontend
start /B cmd /c "npm run dev > ..\logs\frontend.log 2>&1"
cd ..
echo [OK] Frontend starting on http://localhost:3000

echo.
echo Waiting for services to initialize...
timeout /t 10 /nobreak >nul

echo.
echo ================================
echo AutoContent is running!
echo ================================
echo.
echo Access Points:
echo - Frontend:    http://localhost:3000
echo - Backend API: http://localhost:8000
echo - API Docs:    http://localhost:8000/docs
echo - Flower:      http://localhost:5555
echo.
echo Logs are in the 'logs' directory
echo.
echo To stop all services, run: stop-local.bat
echo.

pause
