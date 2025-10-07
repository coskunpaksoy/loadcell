#!/usr/bin/env node
/**
 * Windows Package Creator for Load Cell Monitor Pro
 * Creates a complete Windows deployment package
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

console.log('🚀 Creating Windows Deployment Package for Load Cell Monitor Pro');
console.log('================================================================\n');

// Create deployment directory
const deployDir = path.join(__dirname, 'LoadCellMonitorPro-Windows');
const frontendBuildDir = path.join(__dirname, 'frontend', 'build');
const backendDir = path.join(__dirname, 'backend');

// Clean and create deployment directory
if (fs.existsSync(deployDir)) {
    fs.rmSync(deployDir, { recursive: true });
}
fs.mkdirSync(deployDir, { recursive: true });

console.log('📁 Creating directory structure...');

// Create subdirectories
const dirs = [
    'backend',
    'frontend',
    'scripts',
    'docs'
];

dirs.forEach(dir => {
    fs.mkdirSync(path.join(deployDir, dir), { recursive: true });
    console.log(`✅ Created ${dir}/`);
});

// Copy backend files
console.log('\n📦 Copying backend files...');
const backendFiles = [
    'server.py',
    'serial_handler.py', 
    'requirements.txt',
    '.env'
];

backendFiles.forEach(file => {
    const srcPath = path.join(backendDir, file);
    const destPath = path.join(deployDir, 'backend', file);
    if (fs.existsSync(srcPath)) {
        fs.copyFileSync(srcPath, destPath);
        console.log(`✅ Copied ${file}`);
    }
});

// Copy frontend build
console.log('\n🌐 Copying frontend build...');
if (fs.existsSync(frontendBuildDir)) {
    copyRecursive(frontendBuildDir, path.join(deployDir, 'frontend'));
    console.log('✅ Frontend build copied');
} else {
    console.log('⚠️  Frontend build not found, creating build...');
    try {
        execSync('yarn --cwd frontend build', { stdio: 'inherit' });
        copyRecursive(frontendBuildDir, path.join(deployDir, 'frontend'));
        console.log('✅ Frontend build created and copied');
    } catch (error) {
        console.error('❌ Failed to build frontend:', error.message);
    }
}

// Create Windows batch scripts
console.log('\n🖥️  Creating Windows scripts...');

// Main launcher script
const launcherScript = `@echo off
title Load Cell Monitor Pro
echo ================================
echo   Load Cell Monitor Pro v1.0
echo   Professional Load Cell System
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

REM Check if Node.js is installed  
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Please install Node.js from nodejs.org
    pause
    exit /b 1
)

echo ✅ Python and Node.js found
echo.

REM Install Python dependencies
echo 📦 Installing Python dependencies...
cd backend
python -m pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ❌ Failed to install Python dependencies
    pause
    exit /b 1
)
cd ..

REM Start MongoDB (if available)
echo 🗄️  Checking MongoDB...
mongod --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  MongoDB not found - using embedded database
) else (
    echo ✅ MongoDB available
)

REM Start backend server
echo 🚀 Starting Load Cell Backend Server...
start "Load Cell Backend" cmd /k "cd backend && python -m uvicorn server:app --host 0.0.0.0 --port 8001"

REM Wait for backend to start
echo ⏳ Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

REM Start frontend server
echo 🌐 Starting Frontend Interface...
start "Load Cell Frontend" cmd /k "cd frontend && python -m http.server 3000"

REM Wait a bit more
timeout /t 3 /nobreak >nul

REM Open browser
echo 🌍 Opening Load Cell Monitor Pro...
start http://localhost:3000

echo.
echo ✅ Load Cell Monitor Pro is starting!
echo 📖 Check the documentation in docs/ folder
echo 🔧 Configure RS232 connection in Settings tab
echo.
echo Press any key to exit this window (servers will continue running)
pause >nul
`;

// Installation script
const installScript = `@echo off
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
set INSTALL_DIR=%ProgramFiles%\\LoadCellSystems\\LoadCellMonitorPro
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
    set INSTALL_DIR=%USERPROFILE%\\LoadCellMonitorPro
    if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
    xcopy /E /I /Y . "%INSTALL_DIR%" >nul
)

echo ✅ Files copied successfully

REM Create desktop shortcut
echo 🖥️  Creating desktop shortcut...
powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%USERPROFILE%\\Desktop\\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_DIR%\\LoadCellMonitor.bat';$s.IconLocation='%INSTALL_DIR%\\docs\\icon.ico';$s.Save()"

REM Create start menu entry
echo 📋 Creating start menu entry...
if not exist "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Load Cell Systems" (
    mkdir "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Load Cell Systems"
)
powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Load Cell Systems\\Load Cell Monitor Pro.lnk');$s.TargetPath='%INSTALL_DIR%\\LoadCellMonitor.bat';$s.Save()"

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
`;

// Python requirements for standalone
const requirementsTxt = `fastapi==0.110.1
uvicorn==0.25.0
pymongo==4.5.0
motor==3.3.1
pyserial>=3.5
psutil>=5.9.0
python-dotenv>=1.0.1
pydantic>=2.6.4
websockets>=12.0
pandas>=2.2.0
numpy>=1.26.0
python-multipart>=0.0.9
`;

// Write scripts
fs.writeFileSync(path.join(deployDir, 'LoadCellMonitor.bat'), launcherScript);
fs.writeFileSync(path.join(deployDir, 'scripts', 'install.bat'), installScript);
fs.writeFileSync(path.join(deployDir, 'backend', 'requirements.txt'), requirementsTxt);

console.log('✅ LoadCellMonitor.bat created');
console.log('✅ install.bat created');
console.log('✅ requirements.txt updated');

// Create documentation
console.log('\n📖 Creating documentation...');

const readmeTxt = `Load Cell Monitor Pro v1.0.0
===============================

Professional Load Cell Monitoring System with RS232 Serial Port Support

QUICK START:
1. Run install.bat as Administrator (recommended)
   OR
2. Double-click LoadCellMonitor.bat

REQUIREMENTS:
- Windows 10/11 (64-bit)  
- Python 3.8+ (download from python.org)
- Node.js 16+ (download from nodejs.org)
- RS232 Serial Port or USB-to-RS232 adapter

FEATURES:
✅ Real-time weight monitoring (2Hz update rate)
✅ RS232 serial communication with auto-detection  
✅ Multiple protocol support (Standard, Mettler, Sartorius, Ohaus)
✅ Precision calibration with known weights
✅ Auto tare (zero) functionality
✅ Min/Max value tracking
✅ Configurable alarm system
✅ Historical data analysis
✅ CSV data export
✅ System information management
✅ Modern Windows UI

USAGE:
1. Connect your load cell via RS232 cable
2. Launch the application
3. Go to Settings → RS232 Serial Port
4. Select your COM port and baud rate
5. Click "Bağlan" (Connect)
6. Switch to "İzleme" (Monitor) tab
7. Use "Kalibre Et" to calibrate with known weights

SUPPORTED PROTOCOLS:
- Standard Format: [weight] [unit]
- Mettler Toledo: S [weight] [unit]  
- Sartorius: [weight] [unit] [status]
- Ohaus: [weight] [unit] [status]
- Custom: WEIGHT:[weight],UNIT:[unit]

SUPPORTED BAUD RATES:
1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200

TROUBLESHOOTING:
- If COM port not detected: Check Device Manager → Ports
- If connection fails: Try different baud rate
- If no weight data: Verify load cell power and cable
- If installation fails: Run install.bat as Administrator

SUPPORT:
Email: support@loadcellsystems.com
Website: www.loadcellsystems.com

Copyright (c) 2025 Load Cell Systems. All rights reserved.
`;

const technicalDoc = `TECHNICAL DOCUMENTATION
======================

ARCHITECTURE:
- Backend: FastAPI + PySerial + MongoDB
- Frontend: React 19 + Modern UI Components  
- Communication: WebSocket for real-time data
- Database: MongoDB (embedded or standalone)

API ENDPOINTS (Backend runs on port 8001):
- GET  /api/ - System status
- GET  /api/reading/current - Current weight reading
- POST /api/tare - Set tare (zero)
- POST /api/calibrate - Calibration with known weight
- GET/POST /api/settings/alarm - Alarm configuration
- GET/POST /api/settings/system - System information
- GET  /api/serial/ports - Available COM ports
- POST /api/serial/connect - Connect to serial port
- POST /api/serial/disconnect - Disconnect serial port
- GET  /api/serial/status - Connection status
- POST /api/serial/command - Send command to device
- GET  /api/statistics - Data statistics
- GET  /api/readings/history - Historical data
- GET  /api/export/csv - CSV data export

FRONTEND (runs on port 3000):
- İzleme (Monitor): Real-time display
- Ayarlar (Settings): Configuration  
- Geçmiş (History): Data analysis

SERIAL COMMUNICATION:
- Protocol auto-detection
- Configurable timeouts
- Error recovery
- Command interface
- Data parsing for multiple formats

DATA FORMATS:
- Weight precision: 6 decimal places
- Supported units: kg, g, lb, oz
- Timestamp: ISO 8601 format
- Export: CSV with headers

PERFORMANCE:
- Update rate: 2 Hz (configurable)
- Response time: <100ms
- Chart points: 50-point rolling window
- Database: Automatic cleanup

DIRECTORIES:
backend/     - FastAPI server and serial handler
frontend/    - React application (built)
scripts/     - Installation and utility scripts
docs/        - Documentation files

FILES:
LoadCellMonitor.bat - Main launcher
backend/server.py - FastAPI application
backend/serial_handler.py - RS232 communication
backend/requirements.txt - Python dependencies  
frontend/ - Complete React build

For developers: See source code and build scripts in repository.
`;

fs.writeFileSync(path.join(deployDir, 'docs', 'README.txt'), readmeTxt);
fs.writeFileSync(path.join(deployDir, 'docs', 'TECHNICAL.txt'), technicalDoc);

console.log('✅ README.txt created');
console.log('✅ TECHNICAL.txt created');

// Create simple icon (text-based)
const iconContent = 'This folder contains Load Cell Monitor Pro icon files.';
fs.writeFileSync(path.join(deployDir, 'docs', 'icon.txt'), iconContent);

console.log('\n📊 Package Summary:');
console.log('==================');

// Calculate package size
const getDirectorySize = (dirPath) => {
    let totalSize = 0;
    const files = fs.readdirSync(dirPath);
    
    files.forEach(file => {
        const filePath = path.join(dirPath, file);
        const stats = fs.statSync(filePath);
        
        if (stats.isDirectory()) {
            totalSize += getDirectorySize(filePath);
        } else {
            totalSize += stats.size;
        }
    });
    
    return totalSize;
};

const packageSize = getDirectorySize(deployDir);
console.log(`📦 Package location: ${deployDir}`);
console.log(`📊 Package size: ${(packageSize / 1024 / 1024).toFixed(2)} MB`);
console.log(`📁 Files: ${countFiles(deployDir)} files`);

console.log('\n✅ Windows deployment package created successfully!');
console.log('\n🚀 To deploy on Windows:');
console.log('1. Copy the entire LoadCellMonitorPro-Windows folder to Windows PC');
console.log('2. Run scripts/install.bat as Administrator');
console.log('3. Or run LoadCellMonitor.bat directly');

console.log('\n📋 Package Contents:');
console.log('- LoadCellMonitor.bat (Main launcher)');
console.log('- backend/ (FastAPI server + RS232 handler)'); 
console.log('- frontend/ (React application)');
console.log('- scripts/ (Installation scripts)');
console.log('- docs/ (Documentation)');

// Helper functions
function copyRecursive(src, dest) {
    if (!fs.existsSync(dest)) {
        fs.mkdirSync(dest, { recursive: true });
    }
    
    const files = fs.readdirSync(src);
    
    files.forEach(file => {
        const srcPath = path.join(src, file);
        const destPath = path.join(dest, file);
        
        if (fs.statSync(srcPath).isDirectory()) {
            copyRecursive(srcPath, destPath);
        } else {
            fs.copyFileSync(srcPath, destPath);
        }
    });
}

function countFiles(dirPath) {
    let count = 0;
    const files = fs.readdirSync(dirPath);
    
    files.forEach(file => {
        const filePath = path.join(dirPath, file);
        const stats = fs.statSync(filePath);
        
        if (stats.isDirectory()) {
            count += countFiles(filePath);
        } else {
            count++;
        }
    });
    
    return count;
}
