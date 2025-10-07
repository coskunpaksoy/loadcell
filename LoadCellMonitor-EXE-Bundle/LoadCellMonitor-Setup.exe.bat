@echo off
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
    set "INSTALL_PATH=%ProgramFiles%\LoadCellSystems\LoadCellMonitorPro"
    set "INSTALL_TYPE=System"
)
if "%install_choice%"=="2" (
    set "INSTALL_PATH=%USERPROFILE%\LoadCellMonitorPro" 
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
        set "INSTALL_PATH=%USERPROFILE%\LoadCellMonitorPro"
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
set "DESKTOP=%USERPROFILE%\Desktop"
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%DESKTOP%\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\LoadCellMonitor.exe.bat';$s.IconLocation='shell32.dll,21';$s.Description='Professional Load Cell Monitoring System';$s.Save()" 2>nul

:: Start menu shortcut
set "STARTMENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
if not exist "%STARTMENU%\Load Cell Systems" mkdir "%STARTMENU%\Load Cell Systems" 2>nul
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTMENU%\Load Cell Systems\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\LoadCellMonitor.exe.bat';$s.Description='Professional Load Cell Monitoring System';$s.Save()" 2>nul

:: Add to Windows Programs list
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "DisplayName" /t REG_SZ /d "Load Cell Monitor Pro" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "Publisher" /t REG_SZ /d "Load Cell Systems" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "InstallLocation" /t REG_SZ /d "%INSTALL_PATH%" /f >nul 2>&1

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
        start "" "%INSTALL_PATH%\LoadCellMonitor.exe.bat"
    )
)

echo.
echo Thank you for installing Load Cell Monitor Pro!
echo For support, visit: www.loadcellsystems.com
echo.
timeout /t 3 /nobreak >nul
