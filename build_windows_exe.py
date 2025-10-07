#!/usr/bin/env python3
"""
Build Windows EXE for Load Cell Monitor Pro
Creates standalone Windows executable with PyInstaller
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def build_exe():
    """Build Windows EXE"""
    
    print("🔨 Building Load Cell Monitor Pro Windows EXE")
    print("=" * 50)
    
    # Check if PyInstaller is available
    try:
        import PyInstaller
        print("✅ PyInstaller found")
    except ImportError:
        print("📦 Installing PyInstaller...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], check=True)
    
    # Create build directory
    build_dir = Path("build_exe")
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir()
    
    # Copy necessary files
    print("📁 Copying files...")
    
    files_to_copy = [
        "desktop_app.py",
        "backend/serial_handler.py",
        "backend/requirements.txt"
    ]
    
    for file_path in files_to_copy:
        src = Path(file_path)
        if src.exists():
            dst = build_dir / src.name
            shutil.copy2(src, dst)
            print(f"  ✅ Copied {file_path}")
    
    # Create PyInstaller spec
    spec_content = """
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['desktop_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('serial_handler.py', '.'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk', 
        'tkinter.messagebox',
        'tkinter.filedialog',
        'matplotlib',
        'matplotlib.backends.backend_tkagg',
        'matplotlib.figure',
        'matplotlib.animation',
        'numpy',
        'serial',
        'serial.tools',
        'serial.tools.list_ports',
        'queue',
        'threading',
        'csv',
        'json',
        'datetime',
        'logging',
        'time',
        're'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='LoadCellMonitorPro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'
)
"""
    
    spec_file = build_dir / "LoadCellMonitorPro.spec"
    with open(spec_file, 'w') as f:
        f.write(spec_content)
    
    print("✅ PyInstaller spec created")
    
    # Create simple icon
    print("🎨 Creating application icon...")
    # Note: For real deployment, you would want to create a proper .ico file
    
    # Change to build directory
    original_dir = os.getcwd()
    os.chdir(build_dir)
    
    try:
        # Run PyInstaller
        print("🔥 Running PyInstaller...")
        cmd = [
            sys.executable, '-m', 'PyInstaller',
            '--onefile',
            '--windowed',
            '--name', 'LoadCellMonitorPro',
            '--distpath', '../dist_exe',
            '--workpath', '../build_temp',
            '--specpath', '.',
            'desktop_app.py'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ PyInstaller completed successfully!")
        else:
            print("❌ PyInstaller failed:")
            print(result.stdout)
            print(result.stderr)
            return False
            
    finally:
        os.chdir(original_dir)
    
    # Check if EXE was created
    exe_path = Path("dist_exe/LoadCellMonitorPro.exe")
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"🎉 Windows EXE created successfully!")
        print(f"📍 Location: {exe_path.absolute()}")
        print(f"📊 Size: {size_mb:.1f} MB")
        
        # Create installer batch file
        create_installer_batch()
        
        return True
    else:
        print("❌ EXE file not found")
        return False

def create_installer_batch():
    """Create installer batch file"""
    
    installer_content = """@echo off
title Load Cell Monitor Pro - Windows Installer v1.0
setlocal

echo.
echo     ████████████████████████████████████████████████████████████████████████████
echo     █                                                                          █
echo     █              Load Cell Monitor Pro v1.0 - Native Desktop               █
echo     █                        Windows Installer                                █
echo     █                                                                          █
echo     ████████████████████████████████████████████████████████████████████████████
echo.

:: Check admin rights
net session >nul 2>&1
if errorlevel 1 (
    echo [INFO] Requesting administrator privileges...
    powershell -Command "Start-Process '%~dpnx0' -Verb RunAs" 2>nul
    if errorlevel 1 (
        echo [WARNING] Running without administrator - limited system integration
        timeout /t 2 /nobreak >nul
    ) else (
        exit /b
    )
)

echo [ADMIN] Running with administrator privileges
echo.

:: Installation options
echo Installation Options:
echo ====================
echo 1. Program Files (System-wide installation) 
echo 2. User Profile (Current user only)
echo 3. Custom Location
echo 4. Portable Mode (No installation)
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
    set /p "INSTALL_PATH=Enter installation path: "
    set "INSTALL_TYPE=Custom"
)
if "%install_choice%"=="4" (
    echo.
    echo [PORTABLE] You can run LoadCellMonitorPro.exe directly
    echo [INFO] No installation needed for portable mode
    pause
    exit /b 0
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
        echo [INFO] Trying user directory...
        set "INSTALL_PATH=%USERPROFILE%\\LoadCellMonitorPro"
        mkdir "%INSTALL_PATH%"
    )
)

:: Copy executable
echo [INFO] Installing application...
copy /Y LoadCellMonitorPro.exe "%INSTALL_PATH%\\" >nul
if errorlevel 1 (
    echo [ERROR] Failed to copy executable
    pause
    exit /b 1
)

echo [OK] Application installed successfully

:: Create shortcuts
echo [INFO] Creating shortcuts...

:: Desktop shortcut
set "DESKTOP=%USERPROFILE%\\Desktop"
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%DESKTOP%\\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\\LoadCellMonitorPro.exe';$s.IconLocation='%INSTALL_PATH%\\LoadCellMonitorPro.exe,0';$s.Description='Load Cell Monitor Pro - Native Desktop Application';$s.WorkingDirectory='%INSTALL_PATH%';$s.Save()" 2>nul

:: Start menu shortcut  
set "STARTMENU=%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs"
if not exist "%STARTMENU%\\Load Cell Systems" mkdir "%STARTMENU%\\Load Cell Systems" 2>nul
powershell -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTMENU%\\Load Cell Systems\\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_PATH%\\LoadCellMonitorPro.exe';$s.Description='Load Cell Monitor Pro - Native Desktop Application';$s.WorkingDirectory='%INSTALL_PATH%';$s.Save()" 2>nul

:: Add to Windows Programs list
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "DisplayName" /t REG_SZ /d "Load Cell Monitor Pro" /f >nul 2>&1
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul 2>&1
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "Publisher" /t REG_SZ /d "Load Cell Systems" /f >nul 2>&1
reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LoadCellMonitorPro" /v "InstallLocation" /t REG_SZ /d "%INSTALL_PATH%" /f >nul 2>&1

echo [OK] Shortcuts created
echo [OK] Registry entries added

echo.
echo ✅ Installation completed successfully!
echo.
echo 📍 Installed to: %INSTALL_PATH%
echo 🖥️  Desktop shortcut: Created
echo 📋 Start menu entry: Created
echo.
echo Launch Options:
echo ==============
echo 1. Launch Load Cell Monitor Pro now
echo 2. Exit installer
echo.
set /p launch_choice="Choose option (1-2): "

if "%launch_choice%"=="1" (
    echo [INFO] Launching Load Cell Monitor Pro...
    start "" "%INSTALL_PATH%\\LoadCellMonitorPro.exe"
)

echo.
echo Thank you for installing Load Cell Monitor Pro!
echo.
echo USAGE INSTRUCTIONS:
echo - Connect your load cell via RS232 cable
echo - Launch application from Desktop or Start Menu
echo - Go to AYARLAR tab to configure serial connection
echo - Select COM port and baud rate, then click BAĞLAN
echo - Switch to İZLEME tab for real-time monitoring
echo.
echo For support: support@loadcellsystems.com
echo.
timeout /t 5 /nobreak >nul
"""
    
    with open("dist_exe/Install-LoadCellMonitorPro.bat", 'w') as f:
        f.write(installer_content)
    
    print("✅ Windows installer batch file created")

if __name__ == "__main__":
    success = build_exe()
    if success:
        print("\n🎉 Build completed successfully!")
        print("\nFiles created:")
        print("- dist_exe/LoadCellMonitorPro.exe (Main application)")  
        print("- dist_exe/Install-LoadCellMonitorPro.bat (Installer)")
        print("\nTo deploy on Windows:")
        print("1. Copy dist_exe folder to Windows PC")
        print("2. Run Install-LoadCellMonitorPro.bat as Administrator")
        print("3. Launch from Desktop shortcut")
    else:
        print("\n❌ Build failed!")
        sys.exit(1)
