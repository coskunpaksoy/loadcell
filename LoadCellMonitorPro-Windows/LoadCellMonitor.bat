@echo off
title Load Cell Monitor Pro
echo ================================
echo   Load Cell Monitor Pro v1.0
echo   Professional Load Cell System
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

REM Check if Node.js is installed  
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Please install Node.js from nodejs.org
    pause
    exit /b 1
)

echo ✅ Python and Node.js found
echo.

REM Install Python dependencies
echo 📦 Installing Python dependencies...
cd backend
python -m pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ❌ Failed to install Python dependencies
    pause
    exit /b 1
)
cd ..

REM Start MongoDB (if available)
echo 🗄️  Checking MongoDB...
mongod --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  MongoDB not found - using embedded database
) else (
    echo ✅ MongoDB available
)

REM Start backend server
echo 🚀 Starting Load Cell Backend Server...
start "Load Cell Backend" cmd /k "cd backend && python -m uvicorn server:app --host 0.0.0.0 --port 8001"

REM Wait for backend to start
echo ⏳ Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

REM Start frontend server
echo 🌐 Starting Frontend Interface...
start "Load Cell Frontend" cmd /k "cd frontend && python -m http.server 3000"

REM Wait a bit more
timeout /t 3 /nobreak >nul

REM Open browser
echo 🌍 Opening Load Cell Monitor Pro...
start http://localhost:3000

echo.
echo ✅ Load Cell Monitor Pro is starting!
echo 📖 Check the documentation in docs/ folder
echo 🔧 Configure RS232 connection in Settings tab
echo.
echo Press any key to exit this window (servers will continue running)
pause >nul
