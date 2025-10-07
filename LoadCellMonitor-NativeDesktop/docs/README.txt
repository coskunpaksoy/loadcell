Load Cell Monitor Pro v1.0.0 - Native Desktop Application
============================================================

NATIVE WINDOWS DESKTOP APPLICATION
- No browser required - runs as native Windows application
- Direct hardware integration with RS232 serial ports
- Offline operation - no internet connection needed
- Professional Windows UI with native controls

QUICK START:
1. Run scripts/Install-Desktop.bat as Administrator (recommended)
   OR
2. Double-click LoadCellMonitor-Desktop.bat (portable mode)

SYSTEM REQUIREMENTS:
- Windows 10/11 (64-bit)
- Node.js 16+ (download from nodejs.org)
- Python 3.8+ (download from python.org)  
- RS232 Serial Port or USB-to-RS232 adapter

FEATURES:
✅ Native Windows desktop application
✅ Real-time weight monitoring (2Hz update rate)
✅ RS232 serial communication with auto-detection
✅ Multiple protocol support (Standard, Mettler, Sartorius, Ohaus)
✅ Precision calibration system
✅ Auto tare (zero) functionality
✅ Min/Max value tracking with alarms
✅ Historical data analysis with statistics
✅ CSV data export with native file dialogs
✅ System information management
✅ Windows native notifications
✅ Professional industrial UI design

USAGE:
1. Launch application (Desktop shortcut or LoadCellMonitor-Desktop.bat)
2. Connect load cell via RS232 cable
3. Go to AYARLAR (Settings) → RS232 SERİ PORT BAĞLANTISI
4. Select COM port and baud rate
5. Click BAĞLAN (Connect)
6. Switch to İZLEME (Monitor) for real-time monitoring
7. Use KALİBRE ET for calibration with known weights
8. Use SIFIRLA (TARE) to zero the scale

SUPPORTED LOAD CELL PROTOCOLS:
- Standard: [weight] [unit]
- Mettler Toledo: S [weight] [unit]
- Sartorius: [weight] [unit] [status]  
- Ohaus: [weight] [unit] [status]
- Custom: WEIGHT:[weight],UNIT:[unit]

SUPPORTED BAUD RATES:
1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200

NATIVE DESKTOP FEATURES:
- Window minimize/maximize/close controls
- Native file save/open dialogs for CSV export
- Windows system notifications
- System tray integration
- Native Windows menus
- Keyboard shortcuts
- Multi-monitor support

TROUBLESHOOTING:
- If COM ports not detected: Check Device Manager → Ports
- If connection fails: Try different baud rates
- If no weight data: Verify load cell power and protocol
- If app won't start: Check Node.js and Python installation

INSTALLATION TYPES:
1. System Installation: Program Files (all users)
2. User Installation: User profile (current user)  
3. Custom Installation: User-specified location
4. Portable Mode: Run from any location

TECHNICAL ARCHITECTURE:
- Frontend: Electron + React (native desktop window)
- Backend: FastAPI + PySerial (local server)
- Database: MongoDB (embedded/local)
- Communication: IPC (Inter-Process Communication)
- Real-time: Native event broadcasting (no WebSocket needed)

For support: support@loadcellsystems.com
Documentation: docs/TECHNICAL.txt
