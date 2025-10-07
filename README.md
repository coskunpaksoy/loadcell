# Load Cell Monitor Pro 🏋️‍♂️

**Professional Load Cell Monitoring System with RS232 Serial Port Support**

A comprehensive Windows desktop application for monitoring and analyzing load cell data with real-time visualization, calibration tools, and data export capabilities.

## 🌟 Features

### Core Functionality
- ⚖️ **Real-time Weight Monitoring** - Live weight display with 2Hz update rate
- 🔄 **Auto Tare (Zero)** - Automatic and manual tare functionality 
- ⚙️ **Precision Calibration** - Multi-point calibration with known weights
- 📊 **Live Data Visualization** - Real-time charts and graphs
- 📈 **Min/Max Tracking** - Automatic minimum/maximum weight recording

### RS232 Serial Communication
- 🔌 **Multiple Protocol Support** - Standard, Mettler, Sartorius, Ohaus, Custom protocols
- 📡 **Auto-detection** - Automatic load cell protocol recognition
- 🛠️ **Flexible Configuration** - Configurable baud rates (1200-115200)
- 🔗 **COM Port Management** - Auto-detect available serial ports

### Advanced Features
- 🚨 **Configurable Alarms** - High/low weight limit alerts
- 📋 **System Information** - Part numbers, serial numbers, operator data
- 📊 **Historical Analysis** - 24-hour data analysis and statistics
- 💾 **Data Export** - CSV export for Excel analysis
- 🏢 **Windows Integration** - Native Windows desktop application

### User Interface
- 🎨 **Modern Windows UI** - Clean, intuitive design
- 📱 **Responsive Layout** - Works on various screen sizes
- 🌐 **Turkish Language** - Full Turkish language support
- ⚡ **Real-time Updates** - Live data without page refresh

## 🚀 Quick Start

### System Requirements
- Windows 10/11 (64-bit)
- 2GB RAM minimum
- 500MB available disk space
- RS232 Serial Port (for hardware connection)

### Installation
1. Download `Load-Cell-Monitor-Pro-Setup.exe`
2. Right-click and "Run as Administrator"
3. Follow the installation wizard
4. Launch from Desktop or Start Menu

### Windows Build Process
Run the automated build script:
```bash
node build-windows.js
```

## 📖 Technical Architecture

### Components
- **Backend**: FastAPI + RS232 Serial Handler + MongoDB
- **Frontend**: React + Modern UI Components  
- **Desktop**: Electron Framework
- **Installer**: NSIS Windows Installer

### RS232 Protocol Support
- Standard, Mettler Toledo, Sartorius, Ohaus protocols
- Auto-detection and custom protocol parsing
- Configurable baud rates and connection parameters

## 🔧 Development Environment

This project is designed to run in the Emergent platform development environment with supervisor-managed services.
