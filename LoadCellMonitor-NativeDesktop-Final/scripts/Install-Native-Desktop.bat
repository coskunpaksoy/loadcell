@echo off
title Load Cell Monitor Pro - Native Desktop Installer
setlocal

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █
echo     █          Load Cell Monitor Pro - Native Desktop Installer               █
echo     █                    Gerçek Windows GUI Uygulaması                        █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check admin rights
net session >nul 2>&1
if errorlevel 1 (
    echo [INFO] Yönetici hakları için izin isteniyor...
    powershell -Command "Start-Process '%~dpnx0' -Verb RunAs" 2>nul
    if errorlevel 1 (
        echo [WARNING] Yönetici hakları olmadan devam ediliyor
        timeout /t 2 /nobreak >nul
    ) else (
        exit /b
    )
)

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python bulunamadı!
    echo.
    echo Kurulum Gereksinimleri:
    echo =======================
    echo 1. Python 3.8+ (https://python.org/downloads)
    echo 2. Windows 10/11 (64-bit)
    echo 3. 500MB disk alanı
    echo.
    echo Python'u kurduktan sonra bu installer'ı tekrar çalıştırın.
    echo.
    pause
    exit /b 1
)

echo [OK] Python bulundu
python --version

:: Installation options
echo.
echo Kurulum Seçenekleri:
echo ===================
echo 1. Program Dosyaları (Sistem geneli - Önerilen)
echo 2. Kullanıcı Profili (Sadece mevcut kullanıcı)
echo 3. Özel Konum
echo 4. Taşınabilir Mod (Kurulum yok)
echo.
set /p install_choice="Kurulum tipini seçin (1-4): "

if "%install_choice%"=="1" (
    set "INSTALL_PATH=%ProgramFiles%\LoadCellSystems\LoadCellMonitorPro"
    set "INSTALL_TYPE=System"
)
if "%install_choice%"=="2" (
    set "INSTALL_PATH=%USERPROFILE%\LoadCellMonitorPro"
    set "INSTALL_TYPE=User"
)
if "%install_choice%"=="3" (
    set /p "INSTALL_PATH=Kurulum yolunu girin: "
    set "INSTALL_TYPE=Custom"
)
if "%install_choice%"=="4" (
    echo.
    echo [PORTABLE] LoadCellMonitor-Native.bat dosyasını doğrudan çalıştırabilirsiniz
    echo [INFO] Taşınabilir mod için kurulum gerekli değil
    pause
    exit /b 0
)

echo.
echo [INFO] Kurulum yeri: %INSTALL_PATH%
echo [INFO] Kurulum tipi: %INSTALL_TYPE%
echo.

:: Create installation directory
if not exist "%INSTALL_PATH%" (
    mkdir "%INSTALL_PATH%" 2>nul
    if errorlevel 1 (
        echo [ERROR] Klasör oluşturulamadı: %INSTALL_PATH%
        echo [INFO] Kullanıcı klasörüne kurulacak...
        set "INSTALL_PATH=%USERPROFILE%\LoadCellMonitorPro"
        mkdir "%INSTALL_PATH%"
    )
)

:: Copy application files
echo [INFO] Uygulama dosyaları kopyalanıyor...
xcopy /E /I /Y /Q . "%INSTALL_PATH%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Dosyalar kopyalanamadı
    pause
    exit /b 1
)

echo [OK] Uygulama dosyaları kopyalandı

:: Install Python dependencies
echo [INFO] Python bağımlılıkları kuruluyor...
cd /d "%INSTALL_PATH%\app"
python -m pip install --user matplotlib numpy pyserial >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Bazı Python kütüphaneleri kurulamadı
    echo [INFO] Uygulama çalışmayı deneyecek
) else (
    echo [OK] Python kütüphaneleri kuruldu
)

cd /d "%INSTALL_PATH%"

:: Create shortcuts
echo [INFO] Kısayollar oluşturuluyor...

:: Desktop shortcut
set "DESKTOP=%USERPROFILE%\Desktop"
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%DESKTOP%\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\LoadCellMonitor-Native.bat';$s.IconLocation='shell32.dll,21';$s.Description='Load Cell Monitor Pro - Native Desktop Application';$s.WorkingDirectory='%INSTALL_PATH%';$s.Save()" 2>nul

:: Start menu shortcut
set "STARTMENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
if not exist "%STARTMENU%\Load Cell Systems" mkdir "%STARTMENU%\Load Cell Systems" 2>nul
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTMENU%\Load Cell Systems\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\LoadCellMonitor-Native.bat';$s.Description='Load Cell Monitor Pro - Native Desktop Application';$s.WorkingDirectory='%INSTALL_PATH%';$s.Save()" 2>nul

:: Add to registry
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "DisplayName" /t REG_SZ /d "Load Cell Monitor Pro" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\LoadCellMonitorPro" /v "Publisher" /t REG_SZ /d "Load Cell Systems" /f >nul 2>&1

echo [OK] Sistem entegrasyonu tamamlandı

echo.
echo ✅ Kurulum başarıyla tamamlandı!
echo.
echo 📍 Kurulum yeri: %INSTALL_PATH%
echo 🖥️  Masaüstü kısayolu: Oluşturuldu
echo 📋 Başlat menüsü: Oluşturuldu
echo.

echo ÖNEMLI NOTLAR:
echo ==============
echo ✓ Bu GERÇEK Windows GUI uygulamasıdır (HTML/Browser değil)
echo ✓ Tkinter ile native Windows arayüzü
echo ✓ Doğrudan RS232 serial port bağlantısı
echo ✓ İnternet bağlantısı gerektirmez (tamamen offline)
echo ✓ Gerçek load cell protokolleri desteklenir
echo.

echo KULLANIM:
echo ========
echo 1. Desktop kısayolundan başlatın
echo 2. AYARLAR sekmesinde COM port seçin
echo 3. Load cell'i RS232 ile bağlayın
echo 4. BAĞLAN butonuna tıklayın
echo 5. İZLEME sekmesinde gerçek zamanlı ağırlık görün
echo.

echo Başlatma Seçenekleri:
echo =====================
echo 1. Şimdi Load Cell Monitor Pro'yu başlat
echo 2. Installer'dan çık
echo.
set /p launch_choice="Seçeneğiniz (1-2): "

if "%launch_choice%"=="1" (
    echo [INFO] Load Cell Monitor Pro başlatılıyor...
    start "" "%INSTALL_PATH%\LoadCellMonitor-Native.bat"
)

echo.
echo Load Cell Monitor Pro kurulumu için teşekkürler!
echo Destek: support@loadcellsystems.com
echo.
timeout /t 5 /nobreak >nul
