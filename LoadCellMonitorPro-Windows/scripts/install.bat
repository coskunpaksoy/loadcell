@echo off
title Load Cell Monitor Pro - Installation
echo ========================================
echo   Load Cell Monitor Pro Installation
echo ========================================
echo.

REM Check admin rights
net session >nul 2>&1
if errorlevel 1 (
    echo ⚠️  This installer should be run as Administrator for best results
    echo    Right-click and select "Run as Administrator"
    echo.
    pause
)

echo 📦 Installing Load Cell Monitor Pro...
echo.

REM Create program files directory
set INSTALL_DIR=%ProgramFiles%\LoadCellSystems\LoadCellMonitorPro
if not exist "%INSTALL_DIR%" (
    mkdir "%INSTALL_DIR%"
    echo ✅ Created installation directory
)

REM Copy files
echo 📁 Copying program files...
xcopy /E /I /Y . "%INSTALL_DIR%" >nul
if errorlevel 1 (
    echo ❌ Failed to copy files to %INSTALL_DIR%
    echo    Trying local installation...
    set INSTALL_DIR=%USERPROFILE%\LoadCellMonitorPro
    if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
    xcopy /E /I /Y . "%INSTALL_DIR%" >nul
)

echo ✅ Files copied successfully

REM Create desktop shortcut
echo 🖥️  Creating desktop shortcut...
powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%USERPROFILE%\Desktop\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_DIR%\LoadCellMonitor.bat';$s.IconLocation='%INSTALL_DIR%\docs\icon.ico';$s.Save()"

REM Create start menu entry
echo 📋 Creating start menu entry...
if not exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Load Cell Systems" (
    mkdir "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Load Cell Systems"
)
powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\Load Cell Systems\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_DIR%\LoadCellMonitor.bat';$s.Save()"

echo.
echo ✅ Installation completed successfully!
echo.
echo 📍 Installed to: %INSTALL_DIR%
echo 🖥️  Desktop shortcut created
echo 📋 Start menu entry created
echo.
echo 🚀 You can now run Load Cell Monitor Pro from:
echo    - Desktop shortcut
echo    - Start menu
echo    - Or run LoadCellMonitor.bat directly
echo.
echo 📖 See docs/README.txt for usage instructions
echo.
pause
