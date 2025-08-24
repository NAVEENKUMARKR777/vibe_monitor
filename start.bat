@echo off
echo 🚀 Starting Vibe Monitor - Complete Monitoring Solution
echo ==================================================

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker and try again.
    pause
    exit /b 1
)

REM Check if Docker Compose is available
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose is not installed. Please install it and try again.
    pause
    exit /b 1
)

echo 📦 Starting monitoring stack...
docker-compose up -d

echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak >nul

echo 🔍 Checking service status...
docker-compose ps

echo.
echo ✅ Services are starting up!
echo.
echo 🌐 Access your services:
echo    FastAPI Service: http://localhost:8000
echo    Grafana:         http://localhost:3000 (admin/admin)
echo    Prometheus:      http://localhost:9090
echo    Jaeger:          http://localhost:16686
echo.
echo 📊 To generate traffic, run:
echo    python traffic_simulator.py --duration 300 --users 10
echo.
echo 📖 For more information, see README.md
echo.
echo 🛑 To stop all services:
echo    docker-compose down
echo.
pause
