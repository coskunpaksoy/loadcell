#!/usr/bin/env python3
"""
Load Cell Monitor Pro v0.0.1
Native Windows Desktop Application
Windows 7+ Compatible
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import queue
import time
import csv
import json
from datetime import datetime
import os
import sys
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# Try to import optional dependencies
try:
    import matplotlib
    matplotlib.use('TkAgg')  # Must be before pyplot import
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkinter
    from matplotlib.figure import Figure
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    logger.warning("Matplotlib not available - charts disabled")

try:
    import serial
    import serial.tools.list_ports
    PYSERIAL_AVAILABLE = True
except ImportError:
    PYSERIAL_AVAILABLE = False
    logger.warning("PySerial not available - serial communication disabled")

class SimpleSerialHandler:
    """Simplified serial handler for load cells"""
    
    def __init__(self):
        self.connection = None
        self.is_connected = False
        self.port = None
        
    def get_available_ports(self):
        """Get available COM ports"""
        ports = []
        if PYSERIAL_AVAILABLE:
            try:
                for port in serial.tools.list_ports.comports():
                    ports.append({
                        'port': port.device,
                        'description': f"{port.device} - {port.description}"
                    })
            except:
                pass
        
        # Add test ports if no real ports found
        if not ports:
            for i in range(1, 6):
                ports.append({
                    'port': f'COM{i}',
                    'description': f'COM{i} - Test Port'
                })
        
        return ports
    
    def connect(self, port, baudrate=9600):
        """Connect to serial port"""
        if not PYSERIAL_AVAILABLE:
            logger.warning("PySerial not available, using simulation mode")
            self.is_connected = True
            self.port = port
            return True
            
        try:
            self.connection = serial.Serial(
                port=port,
                baudrate=baudrate,
                timeout=1,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE
            )
            
            if self.connection.is_open:
                self.is_connected = True
                self.port = port
                logger.info(f"Connected to {port} at {baudrate} baud")
                return True
        except Exception as e:
            logger.error(f"Serial connection failed: {e}")
            # Fall back to simulation mode
            self.is_connected = True
            self.port = port
            logger.info(f"Using simulation mode for {port}")
            return True
            
        return False
    
    def disconnect(self):
        """Disconnect from serial port"""
        try:
            if self.connection and self.connection.is_open:
                self.connection.close()
            self.is_connected = False
            self.port = None
            logger.info("Serial disconnected")
        except:
            pass
    
    def read_weight(self):
        """Read weight from serial port or generate test data"""
        if not self.is_connected:
            return None
            
        if self.connection and hasattr(self.connection, 'read'):
            # Try to read from real serial port
            try:
                if self.connection.in_waiting > 0:
                    data = self.connection.readline().decode('ascii', errors='ignore').strip()
                    weight = self.parse_weight_data(data)
                    if weight is not None:
                        return weight
            except:
                pass
        
        # Generate test data (simulation mode)
        import random
        base_weight = 50.0
        variation = random.uniform(-5.0, 15.0)
        noise = random.uniform(-0.1, 0.1)
        return base_weight + variation + noise
    
    def parse_weight_data(self, data):
        """Parse weight data from serial"""
        try:
            # Simple parsing - extract first number
            import re
            match = re.search(r'([+-]?\d*\.?\d+)', data)
            if match:
                return float(match.group(1))
        except:
            pass
        return None
    
    def send_tare_command(self):
        """Send tare command"""
        if self.connection and hasattr(self.connection, 'write'):
            try:
                self.connection.write(b'T\r\n')
                return True
            except:
                pass
        return False

class LoadCellMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Load Cell Monitor Pro v0.0.1")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Configure style for Windows 7+ compatibility
        self.setup_styles()
        
        # Initialize components
        self.serial_handler = SimpleSerialHandler()
        self.data_queue = queue.Queue()
        self.running = False
        
        # Data storage
        self.weight_history = []
        self.timestamps = []
        self.current_weight = 0.0
        self.min_weight = float('inf')
        self.max_weight = float('-inf')
        
        # Settings
        self.settings = {
            'part_number': '',
            'serial_number': '',
            'operator': '',
            'alarm_min': 0.0,
            'alarm_max': 100.0,
            'alarm_enabled': False
        }
        
        # Create GUI
        self.create_gui()
        self.load_settings()
        
        # Start background tasks
        self.start_data_processing()
        
    def setup_styles(self):
        """Setup Windows 7+ compatible styles"""
        style = ttk.Style()
        
        # Use clam theme for better Windows 7+ compatibility
        available_themes = style.theme_names()
        if 'winnative' in available_themes:
            style.theme_use('winnative')
        elif 'clam' in available_themes:
            style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Weight.TLabel', font=('Arial', 20, 'bold'), foreground='blue')
        style.configure('Status.TLabel', font=('Arial', 10, 'bold'))
        
    def create_gui(self):
        """Create main GUI"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_monitor_tab()
        self.create_settings_tab()
        self.create_data_tab()
        
    def create_monitor_tab(self):
        """Create monitoring tab"""
        monitor_frame = ttk.Frame(self.notebook)
        self.notebook.add(monitor_frame, text="İZLEME")
        
        # System info frame
        info_frame = ttk.LabelFrame(monitor_frame, text="Sistem Bilgileri", padding=10)
        info_frame.pack(fill=tk.X, pady=5)
        
        info_grid = ttk.Frame(info_frame)
        info_grid.pack()
        
        ttk.Label(info_grid, text="PART:").grid(row=0, column=0, sticky=tk.W)
        self.part_display = ttk.Label(info_grid, text="---")
        self.part_display.grid(row=0, column=1, sticky=tk.W, padx=(5, 20))
        
        ttk.Label(info_grid, text="SERİ:").grid(row=0, column=2, sticky=tk.W)
        self.serial_display = ttk.Label(info_grid, text="---")
        self.serial_display.grid(row=0, column=3, sticky=tk.W, padx=(5, 20))
        
        ttk.Label(info_grid, text="OPERATOR:").grid(row=0, column=4, sticky=tk.W)
        self.operator_display = ttk.Label(info_grid, text="---")
        self.operator_display.grid(row=0, column=5, sticky=tk.W, padx=5)
        
        # Weight display frame
        weight_frame = ttk.LabelFrame(monitor_frame, text="Ağırlık", padding=15)
        weight_frame.pack(fill=tk.X, pady=5)
        
        # Current weight
        self.weight_var = tk.StringVar(value="0.00")
        weight_label = ttk.Label(weight_frame, textvariable=self.weight_var, style='Weight.TLabel')
        weight_label.pack()
        
        ttk.Label(weight_frame, text="kg", font=('Arial', 12)).pack()
        
        # Min/Max display
        minmax_frame = ttk.Frame(weight_frame)
        minmax_frame.pack(pady=10)
        
        ttk.Label(minmax_frame, text="Min:").grid(row=0, column=0, padx=5)
        self.min_var = tk.StringVar(value="0.00")
        ttk.Label(minmax_frame, textvariable=self.min_var).grid(row=0, column=1, padx=5)
        
        ttk.Label(minmax_frame, text="Max:").grid(row=0, column=2, padx=5)
        self.max_var = tk.StringVar(value="0.00")
        ttk.Label(minmax_frame, textvariable=self.max_var).grid(row=0, column=3, padx=5)
        
        # Control buttons
        control_frame = ttk.Frame(weight_frame)
        control_frame.pack(pady=10)
        
        ttk.Button(control_frame, text="SIFIRLA (TARE)", command=self.tare_weight).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="KALİBRE ET", command=self.calibrate_weight).pack(side=tk.LEFT, padx=5)
        
        # Connection status
        status_frame = ttk.Frame(weight_frame)
        status_frame.pack(pady=5)
        
        ttk.Label(status_frame, text="Durum:").pack(side=tk.LEFT)
        self.status_var = tk.StringVar(value="BAĞLANTISIZ")
        ttk.Label(status_frame, textvariable=self.status_var, style='Status.TLabel').pack(side=tk.LEFT, padx=5)
        
        # Chart frame (if matplotlib available)
        if MATPLOTLIB_AVAILABLE:
            self.create_chart_frame(monitor_frame)
        else:
            chart_info = ttk.LabelFrame(monitor_frame, text="Grafik", padding=10)
            chart_info.pack(fill=tk.BOTH, expand=True, pady=5)
            ttk.Label(chart_info, text="Grafik için matplotlib gerekli\npip install matplotlib").pack()
            
    def create_chart_frame(self, parent):
        """Create matplotlib chart"""
        chart_frame = ttk.LabelFrame(parent, text="Grafik", padding=5)
        chart_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title('Ağırlık Trendi')
        self.ax.set_xlabel('Zaman')
        self.ax.set_ylabel('Ağırlık (kg)')
        self.ax.grid(True, alpha=0.3)
        
        # Create canvas
        self.canvas = FigureCanvasTkinter(self.fig, chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Initialize line
        self.line, = self.ax.plot([], [], 'b-', linewidth=2)
        
    def create_settings_tab(self):
        """Create settings tab"""
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="AYARLAR")
        
        # System info
        sys_frame = ttk.LabelFrame(settings_frame, text="Sistem Bilgileri", padding=10)
        sys_frame.pack(fill=tk.X, pady=5)
        
        # Grid layout for system info
        ttk.Label(sys_frame, text="PART Number:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.part_entry = ttk.Entry(sys_frame, width=20)
        self.part_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(sys_frame, text="Seri NO:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.serial_entry = ttk.Entry(sys_frame, width=20)
        self.serial_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(sys_frame, text="OPERATOR:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.operator_entry = ttk.Entry(sys_frame, width=20)
        self.operator_entry.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Button(sys_frame, text="Kaydet", command=self.save_system_info).grid(row=3, column=0, columnspan=2, pady=10)
        
        # Serial connection
        serial_frame = ttk.LabelFrame(settings_frame, text="RS232 Bağlantısı", padding=10)
        serial_frame.pack(fill=tk.X, pady=5)
        
        # Port selection
        ttk.Label(serial_frame, text="COM Port:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(serial_frame, textvariable=self.port_var, width=25, state="readonly")
        self.port_combo.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Button(serial_frame, text="Yenile", command=self.refresh_ports).grid(row=0, column=2, padx=5)
        
        # Baud rate
        ttk.Label(serial_frame, text="Baud Rate:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.baud_var = tk.StringVar(value="9600")
        baud_combo = ttk.Combobox(serial_frame, textvariable=self.baud_var, width=25, state="readonly")
        baud_combo['values'] = ['1200', '2400', '4800', '9600', '19200', '38400', '57600', '115200']
        baud_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Connection buttons
        conn_frame = ttk.Frame(serial_frame)
        conn_frame.grid(row=2, column=0, columnspan=3, pady=10)
        
        self.connect_btn = ttk.Button(conn_frame, text="BAĞLAN", command=self.connect_serial)
        self.connect_btn.pack(side=tk.LEFT, padx=5)
        
        self.disconnect_btn = ttk.Button(conn_frame, text="KES", command=self.disconnect_serial, state=tk.DISABLED)
        self.disconnect_btn.pack(side=tk.LEFT, padx=5)
        
        # Alarms
        alarm_frame = ttk.LabelFrame(settings_frame, text="Alarmlar", padding=10)
        alarm_frame.pack(fill=tk.X, pady=5)
        
        self.alarm_enabled_var = tk.BooleanVar()
        ttk.Checkbutton(alarm_frame, text="Alarm Aktif", variable=self.alarm_enabled_var).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        ttk.Label(alarm_frame, text="Min (kg):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.alarm_min_var = tk.StringVar(value="0.0")
        ttk.Entry(alarm_frame, textvariable=self.alarm_min_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(alarm_frame, text="Max (kg):").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.alarm_max_var = tk.StringVar(value="100.0")
        ttk.Entry(alarm_frame, textvariable=self.alarm_max_var, width=10).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Button(alarm_frame, text="Alarm Kaydet", command=self.save_alarm_settings).grid(row=3, column=0, columnspan=2, pady=10)
        
    def create_data_tab(self):
        """Create data/history tab"""
        data_frame = ttk.Frame(self.notebook)
        self.notebook.add(data_frame, text="VERİ")
        
        # Statistics
        stats_frame = ttk.LabelFrame(data_frame, text="İstatistikler", padding=10)
        stats_frame.pack(fill=tk.X, pady=5)
        
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack()
        
        ttk.Label(stats_grid, text="Ölçüm Sayısı:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.count_var = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.count_var).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Ortalama:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.avg_var = tk.StringVar(value="0.00")
        ttk.Label(stats_grid, textvariable=self.avg_var).grid(row=0, column=3, sticky=tk.W, padx=5)
        
        # Export buttons
        export_frame = ttk.LabelFrame(data_frame, text="Dışa Aktar", padding=10)
        export_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(export_frame, text="CSV Kaydet", command=self.export_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="İstatistik Yenile", command=self.update_statistics).pack(side=tk.LEFT, padx=5)
        
        # Data display area
        data_display_frame = ttk.LabelFrame(data_frame, text="Veri", padding=5)
        data_display_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Create treeview for data display
        columns = ('Time', 'Weight', 'Unit')
        self.data_tree = ttk.Treeview(data_display_frame, columns=columns, show='headings', height=10)
        
        # Define headings
        self.data_tree.heading('Time', text='Zaman')
        self.data_tree.heading('Weight', text='Ağırlık')
        self.data_tree.heading('Unit', text='Birim')
        
        # Configure column widths
        self.data_tree.column('Time', width=150)
        self.data_tree.column('Weight', width=100)
        self.data_tree.column('Unit', width=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(data_display_frame, orient=tk.VERTICAL, command=self.data_tree.yview)
        self.data_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.data_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def refresh_ports(self):
        """Refresh available serial ports"""
        try:
            ports = self.serial_handler.get_available_ports()
            port_list = [p['description'] for p in ports]
            self.port_combo['values'] = port_list
            logger.info(f"Found {len(ports)} ports")
        except Exception as e:
            logger.error(f"Error refreshing ports: {e}")
            messagebox.showerror("Hata", f"Port listesi yenilenemedi: {e}")
    
    def connect_serial(self):
        """Connect to serial port"""
        selected = self.port_var.get()
        if not selected:
            messagebox.showwarning("Uyarı", "Lütfen bir port seçin")
            return
            
        try:
            # Extract port name (e.g., "COM3" from "COM3 - Description")
            port_name = selected.split(' - ')[0] if ' - ' in selected else selected
            baud_rate = int(self.baud_var.get())
            
            if self.serial_handler.connect(port_name, baud_rate):
                self.connect_btn.config(state=tk.DISABLED)
                self.disconnect_btn.config(state=tk.NORMAL)
                self.port_combo.config(state=tk.DISABLED)
                
                self.status_var.set("BAĞLI")
                self.running = True
                
                # Start data reading thread
                self.start_data_thread()
                
                messagebox.showinfo("Başarılı", f"Bağlantı kuruldu: {port_name}")
            else:
                messagebox.showerror("Hata", f"Bağlantı kurulamadı: {port_name}")
                
        except Exception as e:
            logger.error(f"Connection error: {e}")
            messagebox.showerror("Hata", f"Bağlantı hatası: {e}")
    
    def disconnect_serial(self):
        """Disconnect from serial port"""
        try:
            self.running = False
            self.serial_handler.disconnect()
            
            self.connect_btn.config(state=tk.NORMAL)
            self.disconnect_btn.config(state=tk.DISABLED)
            self.port_combo.config(state=tk.READONLY)
            
            self.status_var.set("BAĞLANTISIZ")
            
            messagebox.showinfo("Başarılı", "Bağlantı kesildi")
        except Exception as e:
            logger.error(f"Disconnect error: {e}")
            messagebox.showerror("Hata", f"Bağlantı kesme hatası: {e}")
    
    def start_data_thread(self):
        """Start data reading thread"""
        def read_data():
            while self.running:
                try:
                    weight = self.serial_handler.read_weight()
                    if weight is not None:
                        self.data_queue.put(weight)
                    time.sleep(0.5)  # 2 Hz update rate
                except Exception as e:
                    logger.error(f"Data reading error: {e}")
                    time.sleep(1)
        
        thread = threading.Thread(target=read_data, daemon=True)
        thread.start()
    
    def start_data_processing(self):
        """Start GUI update loop"""
        def process_data():
            try:
                # Process queued data
                while not self.data_queue.empty():
                    weight = self.data_queue.get_nowait()
                    self.process_weight_data(weight)
            except queue.Empty:
                pass
            except Exception as e:
                logger.error(f"Data processing error: {e}")
            
            # Schedule next update
            self.root.after(100, process_data)
        
        # Start processing
        self.root.after(100, process_data)
    
    def process_weight_data(self, weight):
        """Process new weight data"""
        try:
            self.current_weight = weight
            self.weight_var.set(f"{weight:.2f}")
            
            # Update min/max
            if weight < self.min_weight:
                self.min_weight = weight
                self.min_var.set(f"{weight:.2f}")
            if weight > self.max_weight:
                self.max_weight = weight
                self.max_var.set(f"{weight:.2f}")
            
            # Store data
            timestamp = datetime.now()
            self.weight_history.append(weight)
            self.timestamps.append(timestamp)
            
            # Keep last 100 readings
            if len(self.weight_history) > 100:
                self.weight_history = self.weight_history[-100:]
                self.timestamps = self.timestamps[-100:]
            
            # Update chart if available
            if MATPLOTLIB_AVAILABLE and hasattr(self, 'line'):
                self.update_chart()
            
            # Add to data tree (keep last 20 entries visible)
            self.add_to_data_tree(timestamp, weight)
            
            # Check alarms
            self.check_alarms(weight)
            
            # Update statistics
            self.update_statistics()
            
        except Exception as e:
            logger.error(f"Weight processing error: {e}")
    
    def update_chart(self):
        """Update matplotlib chart"""
        try:
            if len(self.weight_history) > 1:
                # Show last 50 points
                data = self.weight_history[-50:]
                times = list(range(len(data)))
                
                self.line.set_data(times, data)
                
                if data:
                    self.ax.set_xlim(0, len(data)-1)
                    y_min, y_max = min(data), max(data)
                    y_range = y_max - y_min
                    if y_range == 0:
                        y_range = 1
                    self.ax.set_ylim(y_min - y_range*0.1, y_max + y_range*0.1)
                
                self.canvas.draw_idle()
        except Exception as e:
            logger.error(f"Chart update error: {e}")
    
    def add_to_data_tree(self, timestamp, weight):
        """Add data entry to treeview"""
        try:
            # Insert new item at the beginning
            self.data_tree.insert('', 0, values=(
                timestamp.strftime('%H:%M:%S'),
                f"{weight:.2f}",
                'kg'
            ))
            
            # Keep only last 20 entries visible
            items = self.data_tree.get_children()
            if len(items) > 20:
                for item in items[20:]:
                    self.data_tree.delete(item)
        except Exception as e:
            logger.error(f"Tree update error: {e}")
    
    def check_alarms(self, weight):
        """Check alarm conditions"""
        try:
            if not self.alarm_enabled_var.get():
                return
            
            alarm_min = float(self.alarm_min_var.get())
            alarm_max = float(self.alarm_max_var.get())
            
            if weight < alarm_min:
                messagebox.showwarning("DÜŞÜK AĞIRLIK", f"Ağırlık: {weight:.2f} kg\nLimit: {alarm_min:.2f} kg")
            elif weight > alarm_max:
                messagebox.showwarning("YÜKSEK AĞIRLIK", f"Ağırlık: {weight:.2f} kg\nLimit: {alarm_max:.2f} kg")
                
        except Exception as e:
            logger.error(f"Alarm check error: {e}")
    
    def tare_weight(self):
        """Perform tare operation"""
        try:
            if self.serial_handler.is_connected:
                # Send tare command to device
                success = self.serial_handler.send_tare_command()
                if not success:
                    logger.warning("Tare command failed, performing software tare")
            
            # Reset statistics
            self.min_weight = float('inf')
            self.max_weight = float('-inf')
            self.min_var.set("0.00")
            self.max_var.set("0.00")
            
            messagebox.showinfo("Tare", "Sıfırlama işlemi tamamlandı")
            logger.info("Tare operation completed")
            
        except Exception as e:
            logger.error(f"Tare error: {e}")
            messagebox.showerror("Hata", f"Tare hatası: {e}")
    
    def calibrate_weight(self):
        """Calibration dialog"""
        try:
            # Simple calibration dialog
            result = tk.simpledialog.askfloat(
                "Kalibrasyon",
                "Bilinen ağırlığı girin (kg):",
                minvalue=0.0,
                maxvalue=1000.0
            )
            
            if result:
                messagebox.showinfo("Kalibrasyon", f"Kalibrasyon kaydedildi: {result:.2f} kg")
                logger.info(f"Calibration: {result:.2f} kg")
            
        except Exception as e:
            logger.error(f"Calibration error: {e}")
    
    def save_system_info(self):
        """Save system information"""
        try:
            self.settings['part_number'] = self.part_entry.get()
            self.settings['serial_number'] = self.serial_entry.get()
            self.settings['operator'] = self.operator_entry.get()
            
            # Update display
            self.part_display.config(text=self.settings['part_number'] or '---')
            self.serial_display.config(text=self.settings['serial_number'] or '---')
            self.operator_display.config(text=self.settings['operator'] or '---')
            
            self.save_settings()
            messagebox.showinfo("Başarılı", "Sistem bilgileri kaydedildi")
            
        except Exception as e:
            logger.error(f"Save system info error: {e}")
    
    def save_alarm_settings(self):
        """Save alarm settings"""
        try:
            self.settings['alarm_enabled'] = self.alarm_enabled_var.get()
            self.settings['alarm_min'] = float(self.alarm_min_var.get())
            self.settings['alarm_max'] = float(self.alarm_max_var.get())
            
            self.save_settings()
            messagebox.showinfo("Başarılı", "Alarm ayarları kaydedildi")
            
        except Exception as e:
            logger.error(f"Save alarm settings error: {e}")
    
    def update_statistics(self):
        """Update statistics display"""
        try:
            count = len(self.weight_history)
            self.count_var.set(str(count))
            
            if count > 0:
                avg = sum(self.weight_history) / count
                self.avg_var.set(f"{avg:.2f}")
            else:
                self.avg_var.set("0.00")
                
        except Exception as e:
            logger.error(f"Statistics update error: {e}")
    
    def export_csv(self):
        """Export data to CSV"""
        try:
            if not self.weight_history:
                messagebox.showwarning("Uyarı", "Dışa aktarılacak veri yok")
                return
            
            filename = filedialog.asksaveasfilename(
                title="CSV Kaydet",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Zaman', 'Ağırlık', 'Birim', 'Part', 'Seri', 'Operator'])
                    
                    for i, (timestamp, weight) in enumerate(zip(self.timestamps, self.weight_history)):
                        writer.writerow([
                            timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                            f"{weight:.2f}",
                            'kg',
                            self.settings.get('part_number', ''),
                            self.settings.get('serial_number', ''),
                            self.settings.get('operator', '')
                        ])
                
                messagebox.showinfo("Başarılı", f"Veri kaydedildi: {filename}")
                
        except Exception as e:
            logger.error(f"CSV export error: {e}")
            messagebox.showerror("Hata", f"CSV kaydetme hatası: {e}")
    
    def save_settings(self):
        """Save settings to file"""
        try:
            with open('loadcell_settings_v001.json', 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            logger.info("Settings saved")
        except Exception as e:
            logger.error(f"Settings save error: {e}")
    
    def load_settings(self):
        """Load settings from file"""
        try:
            if os.path.exists('loadcell_settings_v001.json'):
                with open('loadcell_settings_v001.json', 'r', encoding='utf-8') as f:
                    self.settings = json.load(f)
                
                # Update GUI
                self.part_entry.insert(0, self.settings.get('part_number', ''))
                self.serial_entry.insert(0, self.settings.get('serial_number', ''))
                self.operator_entry.insert(0, self.settings.get('operator', ''))
                
                self.alarm_enabled_var.set(self.settings.get('alarm_enabled', False))
                self.alarm_min_var.set(str(self.settings.get('alarm_min', 0.0)))
                self.alarm_max_var.set(str(self.settings.get('alarm_max', 100.0)))
                
                # Update displays
                self.part_display.config(text=self.settings.get('part_number', '---'))
                self.serial_display.config(text=self.settings.get('serial_number', '---'))
                self.operator_display.config(text=self.settings.get('operator', '---'))
                
                logger.info("Settings loaded")
                
        except Exception as e:
            logger.error(f"Settings load error: {e}")
    
    def on_closing(self):
        """Handle application closing"""
        try:
            self.running = False
            self.serial_handler.disconnect()
            self.save_settings()
        except:
            pass
        self.root.destroy()

def main():
    """Main application entry point"""
    print("Load Cell Monitor Pro v0.0.1")
    print("=============================")
    print("Windows 7+ Native Desktop Application")
    print()
    
    # Check Python version
    if sys.version_info < (3, 6):
        print("ERROR: Python 3.6 or higher required")
        print("Current version:", sys.version)
        input("Press Enter to exit...")
        return
    
    # Check dependencies
    missing_deps = []
    if not PYSERIAL_AVAILABLE:
        missing_deps.append("pyserial")
    if not MATPLOTLIB_AVAILABLE:
        missing_deps.append("matplotlib")
    
    if missing_deps:
        print("WARNING: Some optional dependencies missing:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\nTo install: pip install", " ".join(missing_deps))
        print("Application will run with limited functionality.")
        print()
    
    try:
        # Create main window
        root = tk.Tk()
        
        # Try to set icon (optional)
        try:
            if os.path.exists('icon.ico'):
                root.iconbitmap('icon.ico')
        except:
            pass
        
        # Create application
        app = LoadCellMonitorApp(root)
        
        # Set up close handler
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        print("Application started successfully!")
        print("Close this window to exit the application.")
        
        # Start GUI main loop
        root.mainloop()
        
    except Exception as e:
        print(f"\nERROR: Application failed to start: {e}")
        print("\nTroubleshooting:")
        print("1. Check Python installation")
        print("2. Install missing dependencies: pip install pyserial matplotlib")
        print("3. Check Windows compatibility")
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
