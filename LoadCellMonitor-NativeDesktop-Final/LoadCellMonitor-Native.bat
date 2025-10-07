@echo off
title Load Cell Monitor Pro - Native Desktop Application
setlocal EnableDelayedExpansion

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █
echo     █                   Load Cell Monitor Pro v1.0                            █
echo     █                Native Windows Desktop Application                        █
echo     █                  (Bağımsız GUI - Browser Gerektirmez)                   █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python bulunamadı!
    echo.
    echo Python kurulumu gerekli:
    echo 1. https://python.org/downloads adresine gidin
    echo 2. Python 3.8+ sürümünü indirin ve kurun
    echo 3. Kurulum sırasında "Add Python to PATH" seçeneğini işaretleyin
    echo 4. Bu dosyayı tekrar çalıştırın
    echo.
    pause
    exit /b 1
)

echo [OK] Python bulundu:
python --version

:: Install dependencies if needed
if not exist "%~dp0\app\installed.marker" (
    echo.
    echo [INFO] Python bağımlılıkları kuruluyor...
    cd /d "%~dp0\app"
    
    python -m pip install --user matplotlib numpy pyserial >nul 2>&1
    if errorlevel 1 (
        echo [WARNING] Bazı bağımlılıklar kurulamadı
        echo [INFO] Uygulama yine de çalışmayı deneyecek...
    ) else (
        echo. > installed.marker
        echo [OK] Bağımlılıklar başarıyla kuruldu
    )
    cd /d "%~dp0"
)

:: Check if matplotlib is working (requires display)
echo [INFO] GUI kütüphaneleri kontrol ediliyor...
python -c "import matplotlib.pyplot as plt; import tkinter as tk; print('GUI libraries OK')" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] GUI kütüphaneleri tam çalışmayabilir
    echo [INFO] Windows Desktop Environment gerekli
    echo [INFO] Yine de başlatmayı deneyeceğiz...
)

:: Launch native desktop application
echo.
echo [INFO] Load Cell Monitor Pro başlatılıyor...
echo [INFO] Native Windows GUI uygulaması açılacak
echo [INFO] Tarayıcı gerekli değildir - doğrudan Windows arayüzü
echo.

cd /d "%~dp0\app"
python desktop_app.py

:: Check if application ran successfully
if errorlevel 1 (
    echo.
    echo [ERROR] Uygulama başlatılamadı!
    echo.
    echo Olası çözümler:
    echo 1. Python ve pip güncel mi kontrol edin
    echo 2. Antivirus yazılımını geçici kapatın
    echo 3. Yönetici olarak çalıştırın
    echo 4. Windows Display Driver güncel mi kontrol edin
    echo.
    pause
) else (
    echo.
    echo [INFO] Load Cell Monitor Pro kapatıldı
)
