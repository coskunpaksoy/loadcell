@echo off
title Load Cell Monitor Pro - Uninstaller

echo Load Cell Monitor Pro Kaldırma İşlemi
echo =====================================

:: Stop any running processes
taskkill /f /im python.exe /fi "WINDOWTITLE eq Load Cell Monitor Pro*" >nul 2>&1
taskkill /f /im pythonw.exe >nul 2>&1

:: Remove shortcuts
del "%USERPROFILE%\Desktop\Load Cell Monitor Pro.lnk" >nul 2>&1
rmdir /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Load Cell Systems" >nul 2>&1

:: Remove registry entries  
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /f >nul 2>&1

echo ✅ Sistem entegrasyonu temizlendi

:: Remove application files
set /p confirm="Tüm uygulama dosyalarını kaldır? (E/H): "
if /i "%confirm%"=="E" (
    cd /d "%~dp0.."
    rmdir /s /q "%~dp0.."
    echo ✅ Uygulama dosyları kaldırıldı
) else (
    echo ✅ Sadece sistem entegrasyonu kaldırıldı
)

echo.
echo ✅ Kaldırma işlemi tamamlandı
pause
