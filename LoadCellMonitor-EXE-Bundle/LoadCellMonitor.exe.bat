@echo off
setlocal

:: Hide batch file window after startup
if "%1" neq "ELEVATE" (
    powershell -Command "Start-Process cmd.exe -ArgumentList '/c cd /d %CD% && %~dpnx0 ELEVATE' -Verb RunAs -WindowStyle Hidden" 2>nul
    if %ERRORLEVEL% neq 0 (
        echo Starting Load Cell Monitor Pro...
        timeout /t 2 /nobreak >nul
    )
    goto :EOF
)

:: Main application logic
title Load Cell Monitor Pro
mode con: cols=80 lines=25

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █
echo     █                    Load Cell Monitor Pro v1.0                           █
echo     █                Professional Load Cell Monitoring System                 █
echo     █                          Starting Application...                        █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check dependencies
call :check_python
if %ERRORLEVEL% neq 0 exit /b 1

call :check_node  
if %ERRORLEVEL% neq 0 exit /b 1

:: Install dependencies quietly
echo [INFO] Installing dependencies...
cd /d "%~dp0\backend"
python -m pip install -r requirements.txt >nul 2>&1
cd /d "%~dp0"

:: Start backend server in background
echo [INFO] Starting backend server...
start /B "LoadCellBackend" cmd /c "cd /d %~dp0\backend && python -m uvicorn server:app --host 0.0.0.0 --port 8001 >nul 2>&1"

:: Start simple HTTP server for frontend
echo [INFO] Starting frontend server...
start /B "LoadCellFrontend" cmd /c "cd /d %~dp0\frontend && python -m http.server 3000 >nul 2>&1"

:: Wait for servers to start
timeout /t 5 /nobreak >nul

:: Check if servers are running
echo [INFO] Verifying services...
netstat -an | findstr ":8001" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Backend server failed to start
    pause
    exit /b 1
)

netstat -an | findstr ":3000" >nul 2>&1  
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Frontend server failed to start
    pause
    exit /b 1
)

:: Open application in default browser
echo [INFO] Opening Load Cell Monitor Pro...
timeout /t 2 /nobreak >nul
start http://localhost:3000

:: Minimize this window
powershell -Command "(New-Object -ComObject Shell.Application).MinimizeAll()" 2>nul

:: Create system tray notification
powershell -Command "Add-Type -AssemblyName System.Windows.Forms; $notify = New-Object System.Windows.Forms.NotifyIcon; $notify.Icon = [System.Drawing.SystemIcons]::Information; $notify.BalloonTipTitle = 'Load Cell Monitor Pro'; $notify.BalloonTipText = 'Application is running at http://localhost:3000'; $notify.Visible = $true; $notify.ShowBalloonTip(5000)" 2>nul

echo.
echo ✅ Load Cell Monitor Pro is now running!
echo 🌐 Access at: http://localhost:3000  
echo 📊 Backend API: http://localhost:8001
echo.
echo Press any key to show this window, or close to run in background...
pause >nul

:: Show management menu
:menu
cls
echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                     Load Cell Monitor Pro - Control Panel               █
echo     ████████████████████████████████████████████████████████████████████████████
echo.
echo     1. Open Application (Browser)
echo     2. View Backend Status  
echo     3. View System Information
echo     4. Restart Services
echo     5. Stop Application
echo     6. Hide to Background
echo.
set /p choice="Select option (1-6): "

if "%choice%"=="1" start http://localhost:3000 && goto menu
if "%choice%"=="2" goto backend_status
if "%choice%"=="3" goto system_info  
if "%choice%"=="4" goto restart_services
if "%choice%"=="5" goto stop_application
if "%choice%"=="6" goto background
goto menu

:backend_status
echo.
echo Backend Server Status:
echo =====================
curl -s http://localhost:8001/api/ 2>nul || echo ❌ Backend not responding
netstat -an | findstr ":8001" || echo ❌ Port 8001 not listening
echo.
pause
goto menu

:system_info
echo.
echo System Information:
echo ==================
echo Computer: %COMPUTERNAME%
echo User: %USERNAME%
echo OS: %OS%
echo Python: 
python --version 2>nul || echo Not installed
echo Node.js:
node --version 2>nul || echo Not installed
echo.
pause
goto menu

:restart_services
echo.
echo Restarting services...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
timeout /t 2 /nobreak >nul
call :start_services
echo ✅ Services restarted
timeout /t 2 /nobreak >nul
goto menu

:stop_application
echo.
echo Stopping Load Cell Monitor Pro...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
echo ✅ Application stopped
pause
exit /b 0

:background
exit /b 0

:start_services
start /B "LoadCellBackend" cmd /c "cd /d %~dp0\backend && python -m uvicorn server:app --host 0.0.0.0 --port 8001 >nul 2>&1"
start /B "LoadCellFrontend" cmd /c "cd /d %~dp0\frontend && python -m http.server 3000 >nul 2>&1"
exit /b 0

:check_python
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python not found! Please install Python 3.8+ from python.org
    echo [INFO] Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python found
exit /b 0

:check_node
node --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [WARNING] Node.js not found - using Python HTTP server instead
    echo [INFO] For better performance, install Node.js from nodejs.org
)
exit /b 0
