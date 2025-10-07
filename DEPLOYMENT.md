# 🚀 Load Cell Monitor Pro - Windows Deployment Guide

## Windows EXE Kurulum Dosyası Oluşturma

### Seçenek 1: Electron Builder ile Native Windows Build (Önerilen)

#### Gereksinimler
- Windows 10/11 development machine
- Node.js 18+ ve yarn
- Python 3.8+ ve pip
- Git

#### Adımlar
```bash
# 1. Projeyi Windows makinesine klonla
git clone <repository-url>
cd load-cell-monitor

# 2. Bağımlılıkları yükle
yarn install
cd frontend && yarn install && cd ..
pip install -r backend/requirements.txt

# 3. React build oluştur
yarn --cwd frontend build

# 4. Windows installer oluştur
yarn dist-win
```

### Seçenek 2: Portable Executable (Hızlı Çözüm)

#### PyInstaller ile Backend Paketleme
```bash
# Backend için standalone executable
cd backend
pip install pyinstaller
pyinstaller --onefile --add-data "serial_handler.py;." --name LoadCellServer server.py
```

#### Electron ile Frontend Paketleme  
```bash
# Root directory'de
yarn electron-pack
```

### Seçenek 3: Manual Installation Package

#### 1. Dosya Yapısı
```
LoadCellMonitorPro/
├── backend/
│   ├── LoadCellServer.exe
│   └── requirements.txt
├── frontend/
│   └── build/ (React production build)
├── electron/
│   └── LoadCellMonitor.exe
├── install.bat
└── README.txt
```

#### 2. Install Script (install.bat)
```batch
@echo off
echo Load Cell Monitor Pro Installer
echo ================================

echo Installing Python dependencies...
pip install -r backend\requirements.txt

echo Creating desktop shortcut...
powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%USERPROFILE%\Desktop\Load Cell Monitor Pro.lnk');$s.TargetPath='%CD%\LoadCellMonitor.exe';$s.Save()"

echo Installation completed!
pause
```

### Seçenek 4: NSIS Installer (Professional)

#### install.nsi Script
```nsis
!define APPNAME "Load Cell Monitor Pro"
!define COMPANYNAME "Load Cell Systems"
!define DESCRIPTION "Professional Load Cell Monitoring System"
!define VERSIONMAJOR 1
!define VERSIONMINOR 0
!define VERSIONBUILD 0

RequestExecutionLevel admin
Name "${APPNAME}"
OutFile "LoadCellMonitorPro-Setup.exe"
InstallDir "$PROGRAMFILES64\${COMPANYNAME}\${APPNAME}"

Page directory
Page instfiles

Section "Install"
    SetOutPath $INSTDIR
    
    # Backend files
    File /r "backend\*"
    
    # Frontend build
    File /r "frontend\build\*"
    
    # Electron executable
    File "LoadCellMonitor.exe"
    
    # Create shortcuts
    CreateDirectory "$SMPROGRAMS\${APPNAME}"
    CreateShortcut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" "$INSTDIR\LoadCellMonitor.exe"
    CreateShortcut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\LoadCellMonitor.exe"
    
    # Registry entries
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "DisplayName" "${APPNAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "UninstallString" "$INSTDIR\uninstall.exe"
    
    WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\*"
    RMDir /r "$INSTDIR"
    Delete "$DESKTOP\${APPNAME}.lnk"
    Delete "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk"
    RMDir "$SMPROGRAMS\${APPNAME}"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
SectionEnd
```

## 🔧 Mevcut Durumda Çalıştırma (Development)

### Yerel Test
```bash
# Terminal 1: Backend başlat
cd backend
python -m uvicorn server:app --host 0.0.0.0 --port 8001

# Terminal 2: Frontend başlat  
cd frontend
yarn start

# Terminal 3: MongoDB (gerekirse)
mongod
```

### Production Build Test
```bash
# React build oluştur
cd frontend && yarn build

# Serve static files
npx serve -s build -p 3000

# Backend prod mode
cd backend
python -m uvicorn server:app --host 0.0.0.0 --port 8001
```

## 📦 Dağıtım Seçenekleri

### 1. Standalone ZIP Package
- Tüm dosyalar tek ZIP'te
- Python ve Node.js kurulu olmalı
- Manuel dependency kurulumu

### 2. MSI Installer (Windows Installer)
- Professional görünüm
- System integration
- Automatic uninstall

### 3. Portable Application
- USB'de taşınabilir
- Registry gerektirmez
- Hızlı deployment

### 4. Store Distribution
- Microsoft Store
- Auto-update support
- Secure distribution

## 🛠️ Development to Production Checklist

- [ ] Frontend production build test edildi
- [ ] Backend API endpoints çalışıyor
- [ ] Serial port communication test edildi
- [ ] Database bağlantıları configured
- [ ] Error handling implement edildi
- [ ] Logging system aktif
- [ ] Windows service configuration
- [ ] Icon ve branding tamamlandı
- [ ] Installation guide hazırlandı
- [ ] User documentation yazıldı

## 📋 Sistem Gereksinimleri

### Minimum Requirements
- Windows 10 64-bit
- 4GB RAM
- 1GB disk space
- RS232 Serial Port

### Recommended Requirements  
- Windows 11 64-bit
- 8GB RAM
- 2GB disk space
- USB-to-RS232 adapter
- Multiple COM ports

## 🔍 Troubleshooting

### Build Issues
- Python version compatibility
- Node.js dependency conflicts
- Electron builder configuration
- Windows signing certificates

### Runtime Issues
- Serial port permissions
- Firewall blocking ports
- MongoDB connection
- File system permissions

## 📞 Deployment Support

Her deployment seçeneği için detaylı dokümantasyon ve script'ler hazırlanmıştır. Windows makinesinde build yapmak için yukarıdaki adımları takip edin.
