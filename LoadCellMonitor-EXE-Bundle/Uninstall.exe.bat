@echo off
title Load Cell Monitor Pro - Uninstaller

echo Uninstalling Load Cell Monitor Pro...
echo =====================================

:: Stop any running processes
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1

:: Remove shortcuts
del "%USERPROFILE%\Desktop\Load Cell Monitor Pro.lnk" >nul 2>&1
rmdir /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Load Cell Systems" >nul 2>&1

:: Remove registry entries
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /f >nul 2>&1

:: Remove program files
set /p confirm="Remove all program files? (Y/N): "
if /i "%confirm%"=="Y" (
    rmdir /s /q "%~dp0"
)

echo ✅ Uninstallation completed
pause
