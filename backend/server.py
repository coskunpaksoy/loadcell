from fastapi import FastAPI, APIRouter, WebSocket, HTTPException
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import asyncio
import json
import csv
import io
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import random
import math
from serial_handler import serial_handler

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'loadcell_db')]

# Create the main app without a prefix
app = FastAPI(title="Load Cell Monitoring System", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Global variables for load cell simulation and system info
current_weight = 0.0
tare_weight = 0.0
calibration_factor = 1.0
min_weight = float('inf')
max_weight = float('-inf')
alarm_min = 0.0
alarm_max = 100.0
alarm_enabled = False

# System info globals
system_info = {
    "part_number": "",
    "serial_number": "",
    "date_time": "",
    "operator": ""
}

# Serial connection settings
use_serial_connection = False
last_serial_data = None

# Models
class LoadCellReading(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    raw_value: float
    calibrated_weight: float
    tare_applied: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    unit: str = "kg"

class CalibrationData(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    known_weight: float
    raw_reading: float
    calibration_factor: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AlarmSettings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    min_weight: float
    max_weight: float
    enabled: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SystemSettings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tare_weight: float
    calibration_factor: float
    unit: str
    sampling_rate: int  # Hz
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SystemInfo(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    part_number: str
    serial_number: str
    date_time: str
    operator: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SystemInfoCreate(BaseModel):
    part_number: str
    serial_number: str  
    date_time: str
    operator: str

# Load cell simulation functions
def simulate_load_cell_raw_reading():
    """Simulate raw load cell reading with some noise"""
    base_weight = 50.0  # Base weight in kg
    noise = random.uniform(-0.5, 0.5)  # Noise
    drift = math.sin(datetime.now().timestamp() / 60) * 2  # Slow drift
    return base_weight + noise + drift + random.uniform(-10, 50)

def calibrate_reading(raw_value: float) -> float:
    """Apply calibration factor to raw reading"""
    return raw_value * calibration_factor

def apply_tare(calibrated_weight: float) -> float:
    """Apply tare to calibrated weight"""
    return max(0.0, calibrated_weight - tare_weight)

async def get_current_reading() -> LoadCellReading:
    """Get current load cell reading (from serial or simulation)"""
    global current_weight, min_weight, max_weight, last_serial_data
    
    if use_serial_connection and serial_handler.is_connected:
        # Try to get real serial data
        serial_data = serial_handler.get_latest_data()
        if serial_data:
            last_serial_data = serial_data
            raw_value = serial_data['weight']
        elif last_serial_data:
            # Use last known serial data if no new data available
            raw_value = last_serial_data['weight']
        else:
            # Fallback to simulation if no serial data
            raw_value = simulate_load_cell_raw_reading()
    else:
        # Use simulation
        raw_value = simulate_load_cell_raw_reading()
    
    calibrated = calibrate_reading(raw_value)
    final_weight = apply_tare(calibrated)
    
    current_weight = final_weight
    
    # Update min/max
    if final_weight < min_weight:
        min_weight = final_weight
    if final_weight > max_weight:
        max_weight = final_weight
    
    reading = LoadCellReading(
        raw_value=raw_value,
        calibrated_weight=calibrated,
        tare_applied=final_weight,
        unit="kg"  # Default unit, could be from serial data
    )
    
    # Store in database
    await db.readings.insert_one(reading.dict())
    
    return reading

# API Endpoints
@api_router.get("/")
async def root():
    return {"message": "Load Cell Monitoring System API"}

@api_router.get("/reading/current")
async def get_current_weight():
    """Get current weight reading"""
    reading = await get_current_reading()
    return {
        "weight": reading.tare_applied,
        "unit": reading.unit,
        "timestamp": reading.timestamp,
        "raw_value": reading.raw_value,
        "min_weight": min_weight if min_weight != float('inf') else 0,
        "max_weight": max_weight if max_weight != float('-inf') else 0
    }

@api_router.post("/tare")
async def set_tare():
    """Set current weight as tare (zero)"""
    global tare_weight, min_weight, max_weight
    
    if use_serial_connection and serial_handler.is_connected:
        # Send tare command to serial device
        tare_success = serial_handler.tare()
        if tare_success:
            # Wait a moment for the device to process
            await asyncio.sleep(1.0)
            # Get the new reading
            reading = await get_current_reading()
            tare_weight = reading.calibrated_weight
        else:
            # Fallback to manual tare
            raw_value = simulate_load_cell_raw_reading()
            calibrated = calibrate_reading(raw_value)
            tare_weight = calibrated
    else:
        # Simulation mode tare
        raw_value = simulate_load_cell_raw_reading()
        calibrated = calibrate_reading(raw_value)
        tare_weight = calibrated
    
    # Reset min/max after tare
    min_weight = float('inf')
    max_weight = float('-inf')
    
    return {
        "message": "Tare set successfully", 
        "tare_weight": tare_weight,
        "serial_connected": use_serial_connection and serial_handler.is_connected
    }

@api_router.post("/calibrate")
async def calibrate_system(known_weight: float):
    """Calibrate the system with a known weight"""
    global calibration_factor
    raw_value = simulate_load_cell_raw_reading()
    
    if raw_value <= 0:
        raise HTTPException(status_code=400, detail="Invalid raw reading for calibration")
    
    calibration_factor = known_weight / raw_value
    
    # Store calibration data
    cal_data = CalibrationData(
        known_weight=known_weight,
        raw_reading=raw_value,
        calibration_factor=calibration_factor
    )
    await db.calibrations.insert_one(cal_data.dict())
    
    return {
        "message": "Calibration successful",
        "calibration_factor": calibration_factor,
        "known_weight": known_weight,
        "raw_reading": raw_value
    }

@api_router.get("/settings/system")
async def get_system_info():
    """Get system information"""
    return system_info

@api_router.post("/settings/system")
async def set_system_info(info: SystemInfoCreate):
    """Set system information"""
    global system_info
    
    system_info.update({
        "part_number": info.part_number,
        "serial_number": info.serial_number,
        "date_time": info.date_time,
        "operator": info.operator
    })
    
    # Store in database
    system_info_doc = SystemInfo(**system_info)
    await db.system_info.insert_one(system_info_doc.dict())
    
    return {"message": "System information updated successfully", "data": system_info}

@api_router.get("/settings/alarm")
async def get_alarm_settings():
    """Get alarm settings"""
    return {
        "min_weight": alarm_min,
        "max_weight": alarm_max,
        "enabled": alarm_enabled
    }

@api_router.post("/settings/alarm")
async def set_alarm_settings(min_weight: float, max_weight: float, enabled: bool):
    """Set alarm settings"""
    global alarm_min, alarm_max, alarm_enabled
    alarm_min = min_weight
    alarm_max = max_weight
    alarm_enabled = enabled
    
    # Store in database
    alarm_settings = AlarmSettings(
        min_weight=min_weight,
        max_weight=max_weight,
        enabled=enabled
    )
    await db.alarm_settings.insert_one(alarm_settings.dict())
    
    return {"message": "Alarm settings updated successfully"}

@api_router.get("/readings/history")
async def get_reading_history(hours: int = 24):
    """Get historical readings"""
    start_time = datetime.utcnow() - timedelta(hours=hours)
    
    readings = await db.readings.find(
        {"timestamp": {"$gte": start_time}}
    ).sort("timestamp", -1).limit(1000).to_list(1000)
    
    # Convert ObjectId to string for JSON serialization
    for reading in readings:
        if '_id' in reading:
            reading['_id'] = str(reading['_id'])
    
    return readings

@api_router.get("/export/csv")
async def export_readings_csv(hours: int = 24):
    """Export readings to CSV"""
    start_time = datetime.utcnow() - timedelta(hours=hours)
    
    readings = await db.readings.find(
        {"timestamp": {"$gte": start_time}}
    ).sort("timestamp", 1).to_list(None)
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Timestamp', 'Weight (kg)', 'Raw Value', 'Calibrated Weight'])
    
    # Write data
    for reading in readings:
        writer.writerow([
            reading['timestamp'].isoformat(),
            reading['tare_applied'],
            reading['raw_value'],
            reading['calibrated_weight']
        ])
    
    output.seek(0)
    
    def iter_csv():
        yield output.getvalue()
    
    return StreamingResponse(
        iter_csv(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=loadcell_readings.csv"}
    )

@api_router.get("/statistics")
async def get_statistics(hours: int = 24):
    """Get statistical data"""
    start_time = datetime.utcnow() - timedelta(hours=hours)
    
    readings = await db.readings.find(
        {"timestamp": {"$gte": start_time}}
    ).to_list(None)
    
    if not readings:
        return {"message": "No data available"}
    
    weights = [r['tare_applied'] for r in readings]
    
    return {
        "total_readings": len(readings),
        "average_weight": sum(weights) / len(weights),
        "min_weight": min(weights),
        "max_weight": max(weights),
        "current_weight": current_weight,
        "time_range_hours": hours
    }

# Serial Port Management Endpoints
@api_router.get("/serial/ports")
async def get_serial_ports():
    """Get available serial ports"""
    try:
        ports = serial_handler.get_available_ports()
        return {"ports": ports}
    except Exception as e:
        logger.error(f"Error getting serial ports: {e}")
        return {"ports": [], "error": str(e)}

@api_router.post("/serial/connect")
async def connect_serial(port: str, baudrate: int = 9600):
    """Connect to serial port"""
    global use_serial_connection
    try:
        success = serial_handler.connect(port, baudrate)
        if success:
            use_serial_connection = True
            return {
                "message": f"Connected to {port} at {baudrate} baud",
                "connected": True,
                "port": port,
                "baudrate": baudrate
            }
        else:
            return {
                "message": f"Failed to connect to {port}",
                "connected": False,
                "error": "Connection failed"
            }
    except Exception as e:
        logger.error(f"Error connecting to serial: {e}")
        return {"connected": False, "error": str(e)}

@api_router.post("/serial/disconnect")
async def disconnect_serial():
    """Disconnect from serial port"""
    global use_serial_connection
    try:
        serial_handler.disconnect()
        use_serial_connection = False
        return {"message": "Serial disconnected", "connected": False}
    except Exception as e:
        logger.error(f"Error disconnecting serial: {e}")
        return {"error": str(e)}

@api_router.get("/serial/status")
async def get_serial_status():
    """Get serial connection status"""
    try:
        info = serial_handler.get_connection_info()
        info['use_serial'] = use_serial_connection
        return info
    except Exception as e:
        logger.error(f"Error getting serial status: {e}")
        return {"connected": False, "error": str(e)}

@api_router.post("/serial/command")
async def send_serial_command(command: str):
    """Send command to serial device"""
    try:
        if not serial_handler.is_connected:
            return {"success": False, "error": "Not connected to serial device"}
        
        success = serial_handler.send_command(command)
        return {
            "success": success,
            "message": f"Command '{command}' sent" if success else "Failed to send command"
        }
    except Exception as e:
        logger.error(f"Error sending serial command: {e}")
        return {"success": False, "error": str(e)}

# WebSocket for real-time data
@api_router.websocket("/ws/realtime")
async def websocket_realtime(websocket: WebSocket):
    """WebSocket endpoint for real-time weight data"""
    await websocket.accept()
    
    try:
        while True:
            reading = await get_current_reading()
            
            # Check alarms
            alarm_status = None
            if alarm_enabled:
                if reading.tare_applied < alarm_min:
                    alarm_status = f"LOW_WEIGHT_ALARM: {reading.tare_applied:.2f} kg < {alarm_min:.2f} kg"
                elif reading.tare_applied > alarm_max:
                    alarm_status = f"HIGH_WEIGHT_ALARM: {reading.tare_applied:.2f} kg > {alarm_max:.2f} kg"
            
            data = {
                "weight": reading.tare_applied,
                "raw_value": reading.raw_value,
                "calibrated_weight": reading.calibrated_weight,
                "unit": reading.unit,
                "timestamp": reading.timestamp.isoformat(),
                "min_weight": min_weight if min_weight != float('inf') else 0,
                "max_weight": max_weight if max_weight != float('-inf') else 0,
                "alarm_status": alarm_status
            }
            
            await websocket.send_json(data)
            await asyncio.sleep(0.5)  # 2 Hz sampling rate
            
    except Exception as e:
        logging.error(f"WebSocket error: {e}")
        await websocket.close()

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()