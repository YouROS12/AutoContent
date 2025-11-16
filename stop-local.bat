@echo off
REM AutoContent Local Stop Script for Windows

echo ================================
echo Stopping AutoContent Services
echo ================================
echo.

echo [INFO] Stopping services on ports 8000, 3000, 5555...

REM Kill processes on port 8000 (Backend)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do (
    echo [OK] Stopping Backend (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill processes on port 3000 (Frontend)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000 ^| findstr LISTENING') do (
    echo [OK] Stopping Frontend (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill processes on port 5555 (Flower)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5555 ^| findstr LISTENING') do (
    echo [OK] Stopping Flower (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill Celery workers
taskkill /F /IM celery.exe >nul 2>&1
echo [OK] Celery workers stopped

REM Kill any Node processes (may stop other Node apps!)
REM taskkill /F /IM node.exe >nul 2>&1

echo.
echo [OK] All AutoContent services stopped
echo.
echo To start again, run: start-local.bat
echo.

pause
