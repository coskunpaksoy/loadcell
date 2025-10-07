#!/usr/bin/env python3
"""
Build script for creating Windows executable from FastAPI backend
"""

import PyInstaller.__main__
import os
import sys
import shutil

def build_backend_executable():
    """Build backend executable using PyInstaller"""
    
    print("🔨 Building Load Cell Backend Executable...")
    
    # PyInstaller arguments
    args = [
        'server.py',                          # Main script
        '--onefile',                          # Single executable file
        '--name=LoadCellServer',              # Executable name
        '--add-data=serial_handler.py:.',     # Include serial handler
        '--add-data=.env:.',                  # Include environment file
        '--hidden-import=serial',             # Ensure pyserial is included
        '--hidden-import=motor',              # Ensure motor is included
        '--hidden-import=pymongo',            # Ensure pymongo is included
        '--hidden-import=fastapi',            # Ensure fastapi is included
        '--hidden-import=uvicorn',            # Ensure uvicorn is included
        '--clean',                            # Clean cache
        '--noconfirm',                        # Don't ask for confirmation
        '--console',                          # Show console (for debugging)
    ]
    
    # Run PyInstaller
    PyInstaller.__main__.run(args)
    
    print("✅ Backend executable created!")
    
    # Check if build was successful
    exe_path = os.path.join('dist', 'LoadCellServer.exe')
    if os.path.exists(exe_path):
        size = os.path.getsize(exe_path)
        print(f"📁 Executable: {exe_path}")
        print(f"📊 Size: {size / 1024 / 1024:.2f} MB")
        return True
    else:
        print("❌ Executable not found!")
        return False

if __name__ == "__main__":
    success = build_backend_executable()
    if success:
        print("\n🎉 Backend build completed successfully!")
    else:
        print("\n❌ Backend build failed!")
        sys.exit(1)
