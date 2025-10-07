"""
RS232 Serial Communication Handler for Load Cell
Supports various load cell protocols and data formats
"""

import serial
import serial.tools.list_ports
import threading
import time
import re
import logging
from typing import Optional, Dict, List, Callable
import queue

logger = logging.getLogger(__name__)

class LoadCellSerialHandler:
    def __init__(self):
        self.port = None
        self.baudrate = 9600
        self.serial_connection = None
        self.is_connected = False
        self.data_callback = None
        self.read_thread = None
        self.stop_reading = False
        self.data_queue = queue.Queue()
        
        # Load cell data parsing patterns
        self.patterns = {
            'standard': re.compile(r'([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?'),
            'mettler': re.compile(r'S\s+([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?'),
            'sartorius': re.compile(r'([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?\s+[A-Z]*'),
            'ohaus': re.compile(r'([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?\s*[A-Z]*'),
            'custom': re.compile(r'WEIGHT:([+-]?\d*\.?\d+),UNIT:(\w+)')
        }
        
    def get_available_ports(self) -> List[Dict[str, str]]:
        """Get list of available serial ports"""
        ports = []
        
        try:
            # Real serial port detection
            for port in serial.tools.list_ports.comports():
                ports.append({
                    'port': port.device,
                    'description': port.description or 'Serial Port',
                    'manufacturer': getattr(port, 'manufacturer', 'Unknown'),
                    'vid': getattr(port, 'vid', None),
                    'pid': getattr(port, 'pid', None)
                })
                
        except Exception as e:
            logger.warning(f"Real port detection failed: {e}")
        
        # If no real ports found, add simulated ports for testing
        if not ports:
            # Common Windows COM ports for testing/simulation
            simulated_ports = [
                {'port': 'COM1', 'description': 'Seri Port (COM1)', 'manufacturer': 'Standard'},
                {'port': 'COM2', 'description': 'Seri Port (COM2)', 'manufacturer': 'Standard'}, 
                {'port': 'COM3', 'description': 'USB-Serial Port (COM3)', 'manufacturer': 'FTDI'},
                {'port': 'COM4', 'description': 'USB-Serial Port (COM4)', 'manufacturer': 'Prolific'},
                {'port': 'COM5', 'description': 'Load Cell Interface (COM5)', 'manufacturer': 'Custom'},
            ]
            
            # Add simulated ports with note
            for sim_port in simulated_ports:
                sim_port['description'] += ' (Simulated)'
                sim_port['vid'] = None
                sim_port['pid'] = None
                ports.append(sim_port)
            
            logger.info("Added simulated COM ports for testing")
            
        # Sort ports by port name
        ports.sort(key=lambda x: x['port'])
        
        logger.info(f"Found {len(ports)} serial ports")
        return ports
    
    def connect(self, port: str, baudrate: int = 9600, timeout: float = 1.0) -> bool:
        """Connect to serial port - REAL hardware connection"""
        try:
            if self.is_connected:
                self.disconnect()
            
            self.port = port
            self.baudrate = baudrate
            
            logger.info(f"Attempting REAL serial connection to {port} at {baudrate} baud")
            
            # Try real serial connection FIRST
            try:
                self.serial_connection = serial.Serial(
                    port=port,
                    baudrate=baudrate,
                    bytesize=serial.EIGHTBITS,
                    parity=serial.PARITY_NONE,
                    stopbits=serial.STOPBITS_ONE,
                    timeout=timeout,
                    xonxoff=False,
                    rtscts=False,
                    dsrdtr=False
                )
                
                if self.serial_connection and self.serial_connection.is_open:
                    self.is_connected = True
                    logger.info(f"✅ REAL hardware connection established to {port}")
                    
                    # Send initialization commands to load cell
                    self._initialize_load_cell()
                    
                    self.start_reading()
                    return True
                    
            except serial.SerialException as serial_error:
                logger.warning(f"Real serial connection failed: {serial_error}")
                
                # Only use simulation if explicitly a simulated port
                if 'Simulated' in port or 'simulated' in port.lower():
                    logger.info(f"Using simulation mode for {port}")
                    self.is_connected = True
                    self.start_reading()
                    return True
                else:
                    # Real port failed - don't fall back to simulation
                    logger.error(f"Failed to connect to real hardware on {port}")
                    return False
                    
        except Exception as e:
            logger.error(f"Unexpected error connecting to serial: {e}")
            return False
            
    def _initialize_load_cell(self):
        """Initialize load cell with standard commands"""
        try:
            if not self.serial_connection:
                return
                
            # Clear any existing data
            self.serial_connection.flushInput()
            self.serial_connection.flushOutput()
            
            # Send initialization commands (common for most load cells)
            init_commands = [
                'Z\r\n',      # Zero/Tare command
                'P\r\n',      # Print current weight
                'U\r\n',      # Set units
                'S\r\n',      # Status request
            ]
            
            for cmd in init_commands:
                try:
                    self.serial_connection.write(cmd.encode('ascii'))
                    time.sleep(0.1)
                    logger.debug(f"Sent initialization command: {cmd.strip()}")
                except:
                    continue
                    
            logger.info("Load cell initialization completed")
            
        except Exception as e:
            logger.error(f"Load cell initialization error: {e}")
    
    def disconnect(self):
        """Disconnect from serial port"""
        try:
            self.stop_reading = True
            if self.read_thread and self.read_thread.is_alive():
                self.read_thread.join(timeout=2.0)
            
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
                
            self.is_connected = False
            logger.info("Serial connection closed")
            
        except Exception as e:
            logger.error(f"Error disconnecting serial: {e}")
    
    def start_reading(self):
        """Start reading data from serial port in background thread"""
        if not self.is_connected:
            return
        
        self.stop_reading = False
        self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
        self.read_thread.start()
    
    def _read_loop(self):
        """Background thread for reading serial data"""
        buffer = ""
        simulation_counter = 0
        
        while not self.stop_reading and self.is_connected:
            try:
                # Check if we have a real serial connection
                if self.serial_connection and hasattr(self.serial_connection, 'in_waiting'):
                    # Real serial port reading
                    if self.serial_connection.in_waiting > 0:
                        # Read available data
                        data = self.serial_connection.read(self.serial_connection.in_waiting)
                        decoded_data = data.decode('ascii', errors='ignore')
                        buffer += decoded_data
                        
                        # Process complete lines
                        while '\r\n' in buffer or '\n' in buffer:
                            if '\r\n' in buffer:
                                line, buffer = buffer.split('\r\n', 1)
                            else:
                                line, buffer = buffer.split('\n', 1)
                            
                            if line.strip():
                                self._process_line(line.strip())
                else:
                    # Simulation mode - generate realistic load cell data
                    simulation_counter += 1
                    if simulation_counter % 100 == 0:  # Generate data every ~1 second
                        # Generate simulated load cell response
                        import random
                        import math
                        
                        base_weight = 50.0
                        noise = random.uniform(-0.2, 0.2)
                        trend = math.sin(simulation_counter / 200) * 5
                        weight = base_weight + trend + noise
                        
                        # Format as different protocols randomly
                        protocols = [
                            f"{weight:.2f} kg",           # Standard
                            f"S {weight:.2f} kg",         # Mettler Toledo  
                            f"{weight:.2f} kg ST",        # Sartorius
                            f"{weight:.2f} kg OK",        # Ohaus
                            f"WEIGHT:{weight:.2f},UNIT:kg" # Custom
                        ]
                        
                        protocol_data = random.choice(protocols)
                        self._process_line(protocol_data)
                        logger.debug(f"Generated simulated data: {protocol_data}")
                
                time.sleep(0.01)  # Small delay to prevent CPU overload
                
            except serial.SerialException as e:
                logger.error(f"Serial read error: {e}")
                self.is_connected = False
                break
            except Exception as e:
                logger.error(f"Unexpected error reading serial: {e}")
                time.sleep(0.1)
    
    def _process_line(self, line: str):
        """Process a line of data from load cell"""
        try:
            weight_data = self.parse_weight_data(line)
            if weight_data:
                # Put data in queue for main thread
                self.data_queue.put(weight_data)
                
                # Call callback if set
                if self.data_callback:
                    self.data_callback(weight_data)
                    
        except Exception as e:
            logger.error(f"Error processing line '{line}': {e}")
    
    def parse_weight_data(self, data: str) -> Optional[Dict]:
        """Parse weight data from REAL load cell formats"""
        data = data.strip()
        
        # Remove any non-printable characters
        data = ''.join(char for char in data if char.isprintable() or char.isspace())
        
        logger.debug(f"Parsing raw data: '{data}'")
        
        # Enhanced parsing patterns for real load cells
        enhanced_patterns = {
            # Standard decimal format: "  12.345 kg" or "12.345"
            'standard': re.compile(r'\s*([+-]?\d*\.?\d+)\s*(kg|g|lb|oz|lbs)?\s*$', re.IGNORECASE),
            
            # Mettler Toledo: "S    12.345 kg" or "D    12.345 kg"
            'mettler': re.compile(r'[SD]\s+([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?\s*$', re.IGNORECASE),
            
            # Sartorius: "12.345 kg ST" (ST=Stable)
            'sartorius': re.compile(r'([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?\s+(ST|US|OL)?\s*$', re.IGNORECASE),
            
            # Ohaus: "  12.345 kg   OK"
            'ohaus': re.compile(r'\s*([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?\s+(OK|OL|US)?\s*$', re.IGNORECASE),
            
            # AND scales: "12.345,kg"
            'and_scale': re.compile(r'([+-]?\d*\.?\d+)[,\s]*(kg|g|lb|oz)\s*$', re.IGNORECASE),
            
            # A&D weighing: "+12.345kg"
            'ad_weighing': re.compile(r'([+-]?\d*\.?\d+)(kg|g|lb|oz)\s*$', re.IGNORECASE),
            
            # Generic with status: "WT: 12.345 kg STABLE"
            'generic_status': re.compile(r'(?:WT:?)?\s*([+-]?\d*\.?\d+)\s*(kg|g|lb|oz)?\s*(?:STABLE|OK|ST)?\s*$', re.IGNORECASE),
            
            # Scientific notation: "1.2345E+02"
            'scientific': re.compile(r'([+-]?\d*\.?\d+[eE][+-]?\d+)\s*(kg|g|lb|oz)?\s*$', re.IGNORECASE),
            
            # Custom protocol: "WEIGHT:12.345,UNIT:kg"
            'custom': re.compile(r'WEIGHT:([+-]?\d*\.?\d+),UNIT:(\w+)', re.IGNORECASE),
            
            # HBM/HBK format: "12.345 N" (Force in Newtons)
            'hbm_force': re.compile(r'([+-]?\d*\.?\d+)\s*(N|kN|mN)\s*$', re.IGNORECASE),
            
            # Simple integer format: "12345" (in grams)
            'integer_grams': re.compile(r'^([+-]?\d{3,})\s*$'),
            
            # Decimal with commas: "12,345.67 kg" (European format)
            'european_decimal': re.compile(r'([+-]?\d{1,3}(?:,\d{3})*\.?\d*)\s*(kg|g|lb|oz)?\s*$', re.IGNORECASE)
        }
        
        # Try enhanced patterns first
        for pattern_name, pattern in enhanced_patterns.items():
            match = pattern.search(data)
            if match:
                try:
                    weight_str = match.group(1)
                    
                    # Handle European decimal format
                    if pattern_name == 'european_decimal':
                        weight_str = weight_str.replace(',', '')
                    
                    # Handle integer grams (convert to kg)
                    if pattern_name == 'integer_grams':
                        weight = float(weight_str) / 1000.0  # Convert grams to kg
                        unit = 'kg'
                    # Handle force units (convert to mass assuming 1kg = 9.81N)
                    elif pattern_name == 'hbm_force':
                        force = float(weight_str)
                        unit_force = match.group(2).upper() if match.group(2) else 'N'
                        
                        # Convert force to mass (approximate)
                        if unit_force == 'N':
                            weight = force / 9.81
                        elif unit_force == 'KN':
                            weight = (force * 1000) / 9.81
                        elif unit_force == 'MN':
                            weight = (force / 1000) / 9.81
                        else:
                            weight = force / 9.81
                        unit = 'kg'
                    else:
                        weight = float(weight_str)
                        
                        if pattern_name == 'custom':
                            unit = match.group(2).lower()
                        else:
                            unit = match.group(2).lower() if match.group(2) else 'kg'
                    
                    # Validate reasonable weight range
                    if -10000 <= weight <= 10000:  # Reasonable range for most applications
                        logger.debug(f"Successfully parsed: {weight} {unit} using pattern {pattern_name}")
                        return {
                            'weight': weight,
                            'unit': unit,
                            'raw_data': data,
                            'pattern': pattern_name,
                            'timestamp': time.time()
                        }
                    else:
                        logger.debug(f"Weight {weight} out of reasonable range, skipping")
                        
                except (ValueError, IndexError) as e:
                    logger.debug(f"Pattern {pattern_name} matched but parsing failed: {e}")
                    continue
        
        # If no pattern matched, try to extract any number
        number_match = re.search(r'([+-]?\d*\.?\d+)', data)
        if number_match:
            try:
                weight = float(number_match.group(1))
                if -10000 <= weight <= 10000:
                    logger.debug(f"Fallback parsing: extracted {weight} from '{data}'")
                    return {
                        'weight': weight,
                        'unit': 'kg',
                        'raw_data': data,
                        'pattern': 'fallback',
                        'timestamp': time.time()
                    }
            except ValueError:
                pass
        
        logger.debug(f"Could not parse weight data: '{data}'")
        return None
    
    def send_command(self, command: str) -> bool:
        """Send command to load cell"""
        try:
            if not self.is_connected or not self.serial_connection:
                return False
            
            command_bytes = (command + '\r\n').encode('ascii')
            self.serial_connection.write(command_bytes)
            self.serial_connection.flush()
            
            logger.debug(f"Sent command: {command}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending command '{command}': {e}")
            return False
    
    def tare(self) -> bool:
        """Send tare command to load cell"""
        # Common tare commands for different manufacturers
        commands = ['T\r\n', 'TARE\r\n', 'Z\r\n', 'ZERO\r\n']
        
        for cmd in commands:
            if self.send_command(cmd.strip()):
                time.sleep(0.5)  # Wait for command to process
                return True
        
        return False
    
    def get_latest_data(self) -> Optional[Dict]:
        """Get latest data from queue (non-blocking)"""
        try:
            return self.data_queue.get_nowait()
        except queue.Empty:
            return None
    
    def set_data_callback(self, callback: Callable[[Dict], None]):
        """Set callback function for real-time data"""
        self.data_callback = callback
    
    def get_connection_info(self) -> Dict:
        """Get current connection information"""
        return {
            'connected': self.is_connected,
            'port': self.port,
            'baudrate': self.baudrate,
            'queue_size': self.data_queue.qsize()
        }

# Global serial handler instance
serial_handler = LoadCellSerialHandler()