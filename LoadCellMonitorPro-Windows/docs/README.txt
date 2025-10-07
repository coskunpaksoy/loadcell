Load Cell Monitor Pro v1.0.0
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
