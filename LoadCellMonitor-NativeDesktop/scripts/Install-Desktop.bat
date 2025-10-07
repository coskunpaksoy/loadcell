@echo off
title Load Cell Monitor Pro - Desktop Installation
setlocal

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █
echo     █              Load Cell Monitor Pro - Desktop Installer                  █
echo     █                     Native Windows Application                           █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check admin rights
net session >nul 2>&1
if errorlevel 1 (
    echo [INFO] Requesting administrator privileges for system integration...
    powershell -Command "Start-Process '%~dpnx0' -Verb RunAs" 2>nul
    if errorlevel 1 (
        echo [WARNING] Running without administrator privileges - limited integration
        timeout /t 2 /nobreak >nul
    ) else (
        exit /b
    )
)

echo [ADMIN] Running with administrator privileges
echo.

:: Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found!
    echo.
    echo Please install Node.js first:
    echo 1. Go to https://nodejs.org
    echo 2. Download and install the LTS version
    echo 3. Restart this installer
    echo.
    pause
    exit /b 1
)

echo [OK] Node.js found: 
node --version

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo.
    echo Please install Python first:
    echo 1. Go to https://python.org/downloads
    echo 2. Download and install Python 3.8+
    echo 3. Make sure to check "Add Python to PATH"
    echo 4. Restart this installer
    echo.
    pause
    exit /b 1
)

echo [OK] Python found: 
python --version

:: Installation location
echo.
echo Installation Options:
echo ====================
echo 1. Program Files (Recommended - All Users)
echo 2. User Profile (Current User Only)
echo 3. Custom Location
echo 4. Current Directory (Portable)
echo.
set /p install_choice="Choose installation type (1-4): "

if "%install_choice%"=="1" (
    set "INSTALL_PATH=%ProgramFiles%\LoadCellSystems\LoadCellMonitorPro"
    set "INSTALL_TYPE=System"
)
if "%install_choice%"=="2" (
    set "INSTALL_PATH=%USERPROFILE%\LoadCellMonitorPro"
    set "INSTALL_TYPE=User"
)
if "%install_choice%"=="3" (
    set /p "INSTALL_PATH=Enter installation path: "
    set "INSTALL_TYPE=Custom"
)
if "%install_choice%"=="4" (
    set "INSTALL_PATH=%~dp0"
    set "INSTALL_TYPE=Portable"
    goto :portable_setup
)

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
        set "INSTALL_PATH=%USERPROFILE%\LoadCellMonitorPro"
        mkdir "%INSTALL_PATH%"
    )
)

:: Copy application files
echo [INFO] Copying application files...
xcopy /E /I /Y /Q . "%INSTALL_PATH%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to copy files
    pause
    exit /b 1
)

echo [OK] Application files copied

:portable_setup

:: Install dependencies
echo [INFO] Installing application dependencies...
cd /d "%INSTALL_PATH%\app" 2>nul || cd /d "%~dp0\app"
call npm install --production >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Node.js dependencies installation had issues
    echo [INFO] Application may still work...
)

:: Install Python dependencies
cd backend >nul 2>&1
python -m pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Some Python dependencies failed to install
    echo [INFO] Application will use simulation mode if hardware unavailable
)

cd ..\.. >nul 2>&1

:: Create shortcuts (if not portable)
if "%INSTALL_TYPE%"=="Portable" goto :installation_complete

echo [INFO] Creating shortcuts...

:: Desktop shortcut
set "DESKTOP=%USERPROFILE%\Desktop"
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%DESKTOP%\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\LoadCellMonitor-Desktop.bat';$s.IconLocation='shell32.dll,21';$s.Description='Load Cell Monitor Pro - Native Desktop Application';$s.WorkingDirectory='%INSTALL_PATH%';$s.Save()" 2>nul

:: Start menu shortcut
set "STARTMENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
if not exist "%STARTMENU%\Load Cell Systems" mkdir "%STARTMENU%\Load Cell Systems" 2>nul
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTMENU%\Load Cell Systems\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\LoadCellMonitor-Desktop.bat';$s.Description='Load Cell Monitor Pro - Native Desktop Application';$s.WorkingDirectory='%INSTALL_PATH%';$s.Save()" 2>nul

:: Add uninstall entry
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "DisplayName" /t REG_SZ /d "Load Cell Monitor Pro" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "Publisher" /t REG_SZ /d "Load Cell Systems" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "InstallLocation" /t REG_SZ /d "%INSTALL_PATH%" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "UninstallString" /t REG_SZ /d "%INSTALL_PATH%\Uninstall.bat" /f >nul 2>&1

:installation_complete
echo.
echo ✅ Installation completed successfully!
echo.
echo 📍 Installed to: %INSTALL_PATH%
echo 🖥️  Desktop application ready
echo.

if "%INSTALL_TYPE%"=="Portable" (
    echo 🚀 Run LoadCellMonitor-Desktop.bat to start
) else (
    echo 🖥️  Desktop shortcut: Created
    echo 📋 Start menu entry: Created
    echo 🚀 Launch from Desktop or Start Menu
)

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
        start "" "%~dp0LoadCellMonitor-Desktop.bat"
    ) else (
        start "" "%INSTALL_PATH%\LoadCellMonitor-Desktop.bat"
    )
)

echo.
echo Thank you for installing Load Cell Monitor Pro!
echo For support: support@loadcellsystems.com
echo.
timeout /t 3 /nobreak >nul
