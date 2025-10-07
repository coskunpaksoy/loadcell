#!/usr/bin/env node
/**
 * Creates a pseudo-executable bundle for Windows
 * Uses batch file wrapper that looks like an .exe
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

console.log('🎯 Creating Windows EXE-style Bundle');
console.log('====================================\n');

const bundleDir = path.join(__dirname, 'LoadCellMonitor-EXE-Bundle');

// Clean and create bundle directory
if (fs.existsSync(bundleDir)) {
    fs.rmSync(bundleDir, { recursive: true });
}
fs.mkdirSync(bundleDir, { recursive: true });

// Create main executable batch file that mimics .exe behavior
const mainExecutable = `@echo off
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
cd /d "%~dp0\\backend"
python -m pip install -r requirements.txt >nul 2>&1
cd /d "%~dp0"

:: Start backend server in background
echo [INFO] Starting backend server...
start /B "LoadCellBackend" cmd /c "cd /d %~dp0\\backend && python -m uvicorn server:app --host 0.0.0.0 --port 8001 >nul 2>&1"

:: Start simple HTTP server for frontend
echo [INFO] Starting frontend server...
start /B "LoadCellFrontend" cmd /c "cd /d %~dp0\\frontend && python -m http.server 3000 >nul 2>&1"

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
start /B "LoadCellBackend" cmd /c "cd /d %~dp0\\backend && python -m uvicorn server:app --host 0.0.0.0 --port 8001 >nul 2>&1"
start /B "LoadCellFrontend" cmd /c "cd /d %~dp0\\frontend && python -m http.server 3000 >nul 2>&1"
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
`;

// Create the main executable
fs.writeFileSync(path.join(bundleDir, 'LoadCellMonitor.exe.bat'), mainExecutable);

// Copy application files
const sourceDir = path.join(__dirname, 'LoadCellMonitorPro-Windows');
if (fs.existsSync(sourceDir)) {
    copyRecursive(path.join(sourceDir, 'backend'), path.join(bundleDir, 'backend'));
    copyRecursive(path.join(sourceDir, 'frontend'), path.join(bundleDir, 'frontend'));
    copyRecursive(path.join(sourceDir, 'docs'), path.join(bundleDir, 'docs'));
}

// Create Windows installer executable
const windowsInstaller = `@echo off
title Load Cell Monitor Pro - Installer v1.0

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █  
echo     █                   Load Cell Monitor Pro - Installer                     █
echo     █                     Professional Load Cell System                       █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check admin rights
net session >nul 2>&1
if errorlevel 1 (
    echo [INFO] Requesting administrator privileges...
    powershell -Command "Start-Process '%~dpnx0' -Verb RunAs" 2>nul
    exit /b
)

echo [ADMIN] Running with administrator privileges
echo.

:: Installation options
echo Installation Options:
echo ====================
echo 1. Install to Program Files (Recommended)
echo 2. Install to User Directory  
echo 3. Portable Installation (Current Directory)
echo 4. Exit
echo.
set /p install_choice="Choose installation type (1-4): "

if "%install_choice%"=="1" (
    set "INSTALL_PATH=%ProgramFiles%\\LoadCellSystems\\LoadCellMonitorPro"
    set "INSTALL_TYPE=System"
)
if "%install_choice%"=="2" (
    set "INSTALL_PATH=%USERPROFILE%\\LoadCellMonitorPro" 
    set "INSTALL_TYPE=User"
)
if "%install_choice%"=="3" (
    set "INSTALL_PATH=%~dp0"
    set "INSTALL_TYPE=Portable"
    goto :create_shortcuts
)
if "%install_choice%"=="4" exit /b 0

echo.
echo [INFO] Installing to: %INSTALL_PATH%
echo [INFO] Installation type: %INSTALL_TYPE%
echo.

:: Create installation directory
if not exist "%INSTALL_PATH%" (
    mkdir "%INSTALL_PATH%" 2>nul
    if errorlevel 1 (
        echo [ERROR] Failed to create directory: %INSTALL_PATH%
        echo [INFO] Falling back to user directory...
        set "INSTALL_PATH=%USERPROFILE%\\LoadCellMonitorPro"
        mkdir "%INSTALL_PATH%"
    )
)

:: Copy files
echo [INFO] Copying application files...
xcopy /E /I /Y /Q . "%INSTALL_PATH%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to copy files
    pause
    exit /b 1
)

:: Create shortcuts
:create_shortcuts
if "%INSTALL_TYPE%"=="Portable" goto :portable_complete

echo [INFO] Creating shortcuts...

:: Desktop shortcut
set "DESKTOP=%USERPROFILE%\\Desktop"
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%DESKTOP%\\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\\LoadCellMonitor.exe.bat';$s.IconLocation='shell32.dll,21';$s.Description='Professional Load Cell Monitoring System';$s.Save()" 2>nul

:: Start menu shortcut
set "STARTMENU=%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs"
if not exist "%STARTMENU%\\Load Cell Systems" mkdir "%STARTMENU%\\Load Cell Systems" 2>nul
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTMENU%\\Load Cell Systems\\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\\LoadCellMonitor.exe.bat';$s.Description='Professional Load Cell Monitoring System';$s.Save()" 2>nul

:: Add to Windows Programs list
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "DisplayName" /t REG_SZ /d "Load Cell Monitor Pro" /f >nul 2>&1
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul 2>&1
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "Publisher" /t REG_SZ /d "Load Cell Systems" /f >nul 2>&1
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "InstallLocation" /t REG_SZ /d "%INSTALL_PATH%" /f >nul 2>&1

echo.
echo ✅ Installation completed successfully!
echo.
echo 📍 Installed to: %INSTALL_PATH%
echo 🖥️  Desktop shortcut: Created
echo 📋 Start menu entry: Created  
echo 📝 Programs list: Added
goto :launch_option

:portable_complete
echo.
echo ✅ Portable installation ready!
echo 📍 Location: %~dp0
echo 🚀 Run: LoadCellMonitor.exe.bat

:launch_option
echo.
echo Launch Options:
echo ==============
echo 1. Launch Load Cell Monitor Pro now
echo 2. Exit installer
echo.
set /p launch_choice="Choose option (1-2): "

if "%launch_choice%"=="1" (
    echo [INFO] Launching Load Cell Monitor Pro...
    if "%INSTALL_TYPE%"=="Portable" (
        start "" "%~dp0LoadCellMonitor.exe.bat"
    ) else (
        start "" "%INSTALL_PATH%\\LoadCellMonitor.exe.bat"
    )
)

echo.
echo Thank you for installing Load Cell Monitor Pro!
echo For support, visit: www.loadcellsystems.com
echo.
timeout /t 3 /nobreak >nul
`;

// Write installer
fs.writeFileSync(path.join(bundleDir, 'LoadCellMonitor-Setup.exe.bat'), windowsInstaller);

// Create uninstaller
const uninstaller = `@echo off
title Load Cell Monitor Pro - Uninstaller

echo Uninstalling Load Cell Monitor Pro...
echo =====================================

:: Stop any running processes
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1

:: Remove shortcuts
del "%USERPROFILE%\\Desktop\\Load Cell Monitor Pro.lnk" >nul 2>&1
rmdir /s /q "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Load Cell Systems" >nul 2>&1

:: Remove registry entries
reg delete "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /f >nul 2>&1

:: Remove program files
set /p confirm="Remove all program files? (Y/N): "
if /i "%confirm%"=="Y" (
    rmdir /s /q "%~dp0"
)

echo ✅ Uninstallation completed
pause
`;

fs.writeFileSync(path.join(bundleDir, 'Uninstall.exe.bat'), uninstaller);

// Copy README
fs.writeFileSync(path.join(bundleDir, 'README.txt'), `Load Cell Monitor Pro v1.0.0 - EXE Bundle
===========================================

INSTALLATION:
1. Run "LoadCellMonitor-Setup.exe.bat" as Administrator
2. Choose installation type
3. Follow the installation wizard

DIRECT USAGE:  
1. Double-click "LoadCellMonitor.exe.bat"
2. Application will start automatically
3. Access via browser at http://localhost:3000

SYSTEM REQUIREMENTS:
- Windows 10/11 (64-bit)
- Python 3.8+ (will prompt to install if missing)
- RS232 Serial Port

The .exe.bat files provide Windows executable-like behavior
while maintaining cross-platform compatibility.

For full documentation, see docs/ folder after installation.
`);

console.log('✅ EXE-style bundle created');

// Create final ZIP
execSync(`cd /app && zip -r LoadCellMonitor-EXE-Bundle-v1.0.zip LoadCellMonitor-EXE-Bundle/`, { stdio: 'inherit' });

console.log('\n📦 Created bundles:');
console.log('1. LoadCellMonitorPro-Windows-v1.0.zip (Standard package)');
console.log('2. LoadCellMonitor-EXE-Bundle-v1.0.zip (EXE-style bundle)');

// Helper function
function copyRecursive(src, dest) {
    if (!fs.existsSync(dest)) {
        fs.mkdirSync(dest, { recursive: true });
    }
    
    const files = fs.readdirSync(src);
    
    files.forEach(file => {
        const srcPath = path.join(src, file);
        const destPath = path.join(dest, file);
        
        if (fs.statSync(srcPath).isDirectory()) {
            copyRecursive(srcPath, destPath);
        } else {
            fs.copyFileSync(srcPath, destPath);
        }
    });
}
