@echo off
title Load Cell Monitor Pro v0.0.1 - Installer
setlocal EnableDelayedExpansion

echo.
echo ████████████████████████████████████████████████████████████████
echo █                                                              █
echo █          Load Cell Monitor Pro v0.0.1 Installer            █
echo █              Windows 7+ Desktop Application                 █
echo █                                                              █
echo ████████████████████████████████████████████████████████████████
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python bulunamadi!
    echo.
    echo GEREKLI KURULUMLAR:
    echo 1. Python 3.6+ yukleyin: https://python.org/downloads
    echo 2. Kurulum sirasinda "Add Python to PATH" secin
    echo 3. Bu installer'i tekrar calistirin
    echo.
    pause
    exit /b 1
)

echo [OK] Python bulundu
python --version

echo.
echo KURULUM SECENEKLERI:
echo ====================
echo 1. Hizli Kurulum (Onerilen)
echo 2. Ozel Konum Secin
echo 3. Tasinabilir Mod
echo.
set /p choice="Secenek (1-3): "

if "%choice%"=="1" (
    set "INSTALL_DIR=%USERPROFILE%\LoadCellMonitorPro"
    set "CREATE_SHORTCUTS=1"
    goto :install
)

if "%choice%"=="2" (
    set /p "INSTALL_DIR=Kurulum yolunu girin: "
    set "CREATE_SHORTCUTS=1"
    goto :install
)

if "%choice%"=="3" (
    set "INSTALL_DIR=%~dp0"
    set "CREATE_SHORTCUTS=0"
    echo [INFO] Tasinabilir mod - kurulum gerektirmez
    goto :install_deps
)

echo [ERROR] Gecersiz secim
pause
exit /b 1

:install
echo.
echo [INFO] Kurulum dizini: %INSTALL_DIR%

:: Create directory
if not exist "%INSTALL_DIR%" (
    mkdir "%INSTALL_DIR%" 2>nul
    if errorlevel 1 (
        echo [ERROR] Dizin olusturulamadi: %INSTALL_DIR%
        set "INSTALL_DIR=%~dp0"
        echo [INFO] Gecici olarak burada calisacak: %INSTALL_DIR%
    )
)

:: Copy files
echo [INFO] Dosyalar kopyalaniyor...
copy /Y "%~dp0loadcell_monitor_v001.py" "%INSTALL_DIR%\" >nul 2>&1
copy /Y "%~dp0requirements_minimal.txt" "%INSTALL_DIR%\" >nul 2>&1

if errorlevel 1 (
    echo [WARNING] Dosya kopyalama sorunu
    set "INSTALL_DIR=%~dp0"
)

:install_deps
:: Install Python dependencies
echo.
echo [INFO] Python kutuphaneleri kuruluyor...
cd /d "%INSTALL_DIR%"

python -m pip install --user --upgrade pip >nul 2>&1

echo   - pyserial kuruluyor...
python -m pip install --user pyserial>=3.4 >nul 2>&1
if errorlevel 1 (
    echo [WARNING] pyserial kurulamadi - RS232 calismaycak
) else (
    echo [OK] pyserial kuruldu
)

echo   - matplotlib kuruluyor...
python -m pip install --user matplotlib>=3.3.0 >nul 2>&1
if errorlevel 1 (
    echo [WARNING] matplotlib kurulamadi - grafik olmayacak
) else (
    echo [OK] matplotlib kuruldu
)

echo   - numpy kuruluyor...
python -m pip install --user numpy>=1.19.0 >nul 2>&1
if errorlevel 1 (
    echo [WARNING] numpy kurulamadi
) else (
    echo [OK] numpy kuruldu
)

:: Create launcher script
echo [INFO] Baslatici olusturuluyor...

set "LAUNCHER_PATH=%INSTALL_DIR%\LoadCellMonitor-v001.bat"

(
echo @echo off
echo title Load Cell Monitor Pro v0.0.1
echo cd /d "%INSTALL_DIR%"
echo python loadcell_monitor_v001.py
echo if errorlevel 1 ^(
echo     echo.
echo     echo [ERROR] Uygulama baslamadi!
echo     echo Cozumler:
echo     echo 1. Python yuklu mu: python --version
echo     echo 2. Kutuphaneler yuklu mu: pip list
echo     echo 3. Antivirusu gecici kapatin
echo     echo.
echo     pause
echo ^)
) > "%LAUNCHER_PATH%"

echo [OK] Baslatici olusturuldu: %LAUNCHER_PATH%

:: Create shortcuts if requested
if "%CREATE_SHORTCUTS%"=="1" (
    echo [INFO] Kisayollar olusturuluyor...
    
    :: Desktop shortcut
    powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%USERPROFILE%\Desktop\Load Cell Monitor Pro v0.0.1.lnk');$s.TargetPath='%LAUNCHER_PATH%';$s.Description='Load Cell Monitor Pro v0.0.1';$s.WorkingDirectory='%INSTALL_DIR%';$s.Save()" 2>nul
    if not errorlevel 1 (
        echo [OK] Masaustu kisayolu olusturuldu
    )
    
    :: Start menu shortcut  
    set "STARTMENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
    if not exist "%STARTMENU%\Load Cell Systems" mkdir "%STARTMENU%\Load Cell Systems" 2>nul
    powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTMENU%\Load Cell Systems\Load Cell Monitor Pro v0.0.1.lnk');$s.TargetPath='%LAUNCHER_PATH%';$s.Description='Load Cell Monitor Pro v0.0.1';$s.WorkingDirectory='%INSTALL_DIR%';$s.Save()" 2>nul
    if not errorlevel 1 (
        echo [OK] Baslat menusu kisayolu olusturuldu
    )
)

:: Test installation
echo.
echo [INFO] Kurulum test ediliyor...
python -c "import tkinter; print('[OK] tkinter (GUI) hazir')" 2>nul
python -c "import serial; print('[OK] pyserial hazir')" 2>nul || echo "[WARNING] pyserial eksik"
python -c "import matplotlib; print('[OK] matplotlib hazir')" 2>nul || echo "[WARNING] matplotlib eksik"

echo.
echo ✅ KURULUM TAMAMLANDI!
echo.
echo 📍 Kurulum yeri: %INSTALL_DIR%
echo 🚀 Baslatmak icin: LoadCellMonitor-v001.bat
if "%CREATE_SHORTCUTS%"=="1" (
    echo 🖥️  Masaustu kisayolu olusturuldu
    echo 📋 Baslat menusu: Load Cell Systems klasoru
)
echo.

echo ONEMLI NOTLAR:
echo ==============
echo ✓ Bu GERCEK Windows GUI uygulamasidir (browser degil)
echo ✓ Python Tkinter native arayuz
echo ✓ RS232 seri port baglantisi
echo ✓ Windows 7, 8, 10, 11 uyumlu
echo ✓ Internet baglantisi gerektirmez
echo.

echo KULLANIM:
echo =========
echo 1. Masaustu kisayolundan baslatin
echo 2. AYARLAR sekmesinde COM port secin
echo 3. Load cell'i RS232 ile baglayın
echo 4. BAGLAN butonuna tiklayin
echo 5. IZLEME sekmesinde gercek zamanli agirlik gorun
echo.

echo Baslat?
echo =======
echo 1. Simdi Load Cell Monitor Pro'yu baslat
echo 2. Daha sonra baslat
echo.
set /p launch_choice="Secim (1-2): "

if "%launch_choice%"=="1" (
    echo [INFO] Load Cell Monitor Pro baslatiliyor...
    start "" "%LAUNCHER_PATH%"
    echo [OK] Uygulama baslatildi
    timeout /t 2 /nobreak >nul
)

echo.
echo Kurulum icin tesekkurler!
echo Destek: loadcellsupport@example.com
echo.
pause
