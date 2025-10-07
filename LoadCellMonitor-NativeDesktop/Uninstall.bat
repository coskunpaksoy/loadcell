@echo off
title Load Cell Monitor Pro - Uninstaller

echo Uninstalling Load Cell Monitor Pro Desktop Application...
echo =======================================================

:: Stop any running processes
taskkill /f /im electron.exe >nul 2>&1
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1

:: Remove shortcuts
del "%USERPROFILE%\Desktop\Load Cell Monitor Pro.lnk" >nul 2>&1
rmdir /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Load Cell Systems" >nul 2>&1

:: Remove registry entries
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /f >nul 2>&1

:: Remove program files
set /p confirm="Remove all application files? (Y/N): "
if /i "%confirm%"=="Y" (
    cd /d "%~dp0.."
    rmdir /s /q "%~dp0.."
    echo ✅ Application files removed
) else (
    echo ✅ Shortcuts and registry entries removed
)

echo ✅ Uninstallation completed
pause
