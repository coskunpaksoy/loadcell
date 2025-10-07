@echo off
title Load Cell Monitor Pro - Native Desktop Application
setlocal

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █
echo     █                   Load Cell Monitor Pro v1.0                            █
echo     █                 Native Windows Desktop Application                       █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check if this is first run
if not exist "%~dp0\app\node_modules" (
    echo [INFO] First time setup - Installing Electron dependencies...
    cd /d "%~dp0\app"
    call npm install --production >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Failed to install Electron dependencies
        echo [INFO] Please ensure Node.js is installed from nodejs.org
        pause
        exit /b 1
    )
    echo [OK] Electron dependencies installed
)

:: Check Python for backend
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

:: Install Python dependencies if needed
if not exist "%~dp0\app\backend\installed.marker" (
    echo [INFO] Installing Python dependencies...
    cd /d "%~dp0\app\backend"
    python -m pip install -r requirements.txt >nul 2>&1
    if errorlevel 1 (
        echo [WARNING] Some Python dependencies failed to install
        echo [INFO] Application will try to continue...
    ) else (
        echo. > installed.marker
        echo [OK] Python dependencies installed
    )
)

:: Start the native desktop application
echo [INFO] Starting Load Cell Monitor Pro Desktop Application...
cd /d "%~dp0\app"

:: Start backend in background
echo [INFO] Starting backend server...
start /B "LoadCellBackend" cmd /c "python backend\server.py >nul 2>&1"

:: Wait for backend to start
timeout /t 3 /nobreak >nul

:: Start Electron application
echo [INFO] Launching desktop application...
call npm start

:: Cleanup on exit
echo [INFO] Stopping background services...
taskkill /f /im python.exe >nul 2>&1

echo.
echo Load Cell Monitor Pro has been closed.
pause
