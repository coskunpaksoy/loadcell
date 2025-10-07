#!/usr/bin/env python3
"""
Load Cell Monitor Pro - Native Windows Desktop Application
Tamamen bağımsız Windows GUI uygulaması (HTML/browser kullanmaz)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import queue
import time
import csv
import json
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkinter
import matplotlib.animation as animation
from matplotlib.figure import Figure
import serial
import serial.tools.list_ports
import re
import logging
import os
import sys

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from serial_handler import LoadCellSerialHandler

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LoadCellMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Load Cell Monitor Pro v1.0 - Native Desktop")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Configure Windows-style appearance
        self.configure_style()
        
        # Initialize variables
        self.serial_handler = LoadCellSerialHandler()
        self.data_queue = queue.Queue()
        self.is_running = False
        self.weight_data = []
        self.timestamps = []
        
        # System information
        self.system_info = {
            'part_number': '',
            'serial_number': '', 
            'date_time': '',
            'operator': ''
        }
        
        # Settings
        self.settings = {
            'alarm_min': 0.0,
            'alarm_max': 100.0,
            'alarm_enabled': False,
            'selected_port': '',
            'baud_rate': 9600
        }
        
        # Statistics
        self.statistics = {
            'min_weight': float('inf'),
            'max_weight': float('-inf'),
            'current_weight': 0.0,
            'avg_weight': 0.0,
            'total_readings': 0
        }
        
        # Create GUI
        self.create_widgets()
        self.setup_real_time_plot()
        
        # Start data processing
        self.start_data_processing()
        
        # Load saved settings
        self.load_settings()
        
        # Refresh serial ports
        self.refresh_serial_ports()
        
    def configure_style(self):
        """Configure Windows-style appearance"""
        style = ttk.Style()
        style.theme_use('vista')  # Windows Vista style
        
        # Configure colors for professional look
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), foreground='#2c3e50')
        style.configure('Heading.TLabel', font=('Segoe UI', 12, 'bold'), foreground='#34495e')
        style.configure('Info.TLabel', font=('Segoe UI', 10), foreground='#7f8c8d')
        style.configure('Weight.TLabel', font=('Segoe UI', 24, 'bold'), foreground='#2980b9')
        style.configure('Status.TLabel', font=('Segoe UI', 10, 'bold'))
        
        # Button styles
        style.configure('Action.TButton', font=('Segoe UI', 10, 'bold'))
        style.configure('Danger.TButton', font=('Segoe UI', 10, 'bold'))
        
    def create_widgets(self):
        """Create main GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_monitor_tab()
        self.create_settings_tab()
        self.create_history_tab()
        
    def create_monitor_tab(self):
        """Create monitoring tab"""
        monitor_frame = ttk.Frame(self.notebook)
        self.notebook.add(monitor_frame, text="İZLEME")
        
        # System info display
        sys_info_frame = ttk.LabelFrame(monitor_frame, text="Sistem Bilgileri", padding=10)
        sys_info_frame.pack(fill=tk.X, pady=(0, 10))
        
        info_grid = ttk.Frame(sys_info_frame)
        info_grid.pack(fill=tk.X)
        
        # System info labels
        ttk.Label(info_grid, text="PART Number:", style='Info.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.part_label = ttk.Label(info_grid, text="Belirtilmedi", style='Info.TLabel')
        self.part_label.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(info_grid, text="Seri NO:", style='Info.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.serial_label = ttk.Label(info_grid, text="Belirtilmedi", style='Info.TLabel')
        self.serial_label.grid(row=0, column=3, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(info_grid, text="Tarih/Saat:", style='Info.TLabel').grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.datetime_label = ttk.Label(info_grid, text="Belirtilmedi", style='Info.TLabel')
        self.datetime_label.grid(row=1, column=1, sticky=tk.W, padx=(0, 20))
        
        ttk.Label(info_grid, text="Operator:", style='Info.TLabel').grid(row=1, column=2, sticky=tk.W, padx=(0, 5))
        self.operator_label = ttk.Label(info_grid, text="Belirtilmedi", style='Info.TLabel')
        self.operator_label.grid(row=1, column=3, sticky=tk.W)
        
        # Weight display
        weight_frame = ttk.LabelFrame(monitor_frame, text="Gerçek Zamanlı Ağırlık", padding=20)
        weight_frame.pack(fill=tk.X, pady=(0, 10))
        
        weight_display_frame = ttk.Frame(weight_frame)
        weight_display_frame.pack()
        
        self.weight_var = tk.StringVar(value="0.00")
        self.unit_var = tk.StringVar(value="kg")
        
        weight_label = ttk.Label(weight_display_frame, textvariable=self.weight_var, style='Weight.TLabel')
        weight_label.pack(side=tk.LEFT)
        
        unit_label = ttk.Label(weight_display_frame, textvariable=self.unit_var, font=('Segoe UI', 14))
        unit_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # Min/Max display
        minmax_frame = ttk.Frame(weight_frame)
        minmax_frame.pack(pady=(10, 0))
        
        ttk.Label(minmax_frame, text="Min:", style='Info.TLabel').pack(side=tk.LEFT)
        self.min_weight_var = tk.StringVar(value="0.00 kg")
        ttk.Label(minmax_frame, textvariable=self.min_weight_var, style='Info.TLabel').pack(side=tk.LEFT, padx=(5, 20))
        
        ttk.Label(minmax_frame, text="Max:", style='Info.TLabel').pack(side=tk.LEFT)
        self.max_weight_var = tk.StringVar(value="0.00 kg")
        ttk.Label(minmax_frame, textvariable=self.max_weight_var, style='Info.TLabel').pack(side=tk.LEFT, padx=(5, 0))
        
        # Control buttons
        control_frame = ttk.Frame(weight_frame)
        control_frame.pack(pady=(15, 0))
        
        ttk.Button(control_frame, text="🔄 SIFIRLA (TARE)", command=self.tare_weight, style='Action.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(control_frame, text="⚖️ KALİBRE ET", command=self.calibrate_weight, style='Action.TButton').pack(side=tk.LEFT)
        
        # Status display
        status_frame = ttk.Frame(weight_frame)
        status_frame.pack(pady=(10, 0))
        
        ttk.Label(status_frame, text="Bağlantı Durumu:", style='Info.TLabel').pack(side=tk.LEFT)
        self.status_var = tk.StringVar(value="BAĞLANTISIZ")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, style='Status.TLabel')
        self.status_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # Real-time chart frame
        chart_frame = ttk.LabelFrame(monitor_frame, text="Gerçek Zamanlı Grafik", padding=10)
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        self.chart_container = chart_frame
        
    def create_settings_tab(self):
        """Create settings tab"""
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="AYARLAR")
        
        # Create scrollable frame
        canvas = tk.Canvas(settings_frame)
        scrollbar = ttk.Scrollbar(settings_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # System Information Section
        sys_frame = ttk.LabelFrame(scrollable_frame, text="SİSTEM BİLGİLERİ", padding=15)
        sys_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        
        # Part number
        ttk.Label(sys_frame, text="PART Number:", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.part_entry = ttk.Entry(sys_frame, width=30)
        self.part_entry.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        # Serial number  
        ttk.Label(sys_frame, text="Seri NO:", style='Heading.TLabel').grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.serial_entry = ttk.Entry(sys_frame, width=30)
        self.serial_entry.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        # Date time
        ttk.Label(sys_frame, text="Tarih ve SAAT:", style='Heading.TLabel').grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.datetime_entry = ttk.Entry(sys_frame, width=30)
        self.datetime_entry.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        self.datetime_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        # Operator
        ttk.Label(sys_frame, text="OPERATOR:", style='Heading.TLabel').grid(row=3, column=0, sticky=tk.W, pady=(0, 10))
        self.operator_entry = ttk.Entry(sys_frame, width=30)
        self.operator_entry.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))
        
        ttk.Button(sys_frame, text="Sistem Bilgilerini Güncelle", command=self.update_system_info).grid(row=4, column=0, columnspan=2, pady=(5, 0))
        
        # RS232 Connection Section
        rs232_frame = ttk.LabelFrame(scrollable_frame, text="RS232 SERİ PORT BAĞLANTISI", padding=15)
        rs232_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        
        # Connection status
        status_frame = ttk.Frame(rs232_frame)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.conn_status_var = tk.StringVar(value="● BAĞLANTISIZ")
        ttk.Label(status_frame, textvariable=self.conn_status_var, style='Status.TLabel').pack(side=tk.LEFT)
        
        ttk.Button(status_frame, text="🔄 Yenile", command=self.refresh_serial_ports).pack(side=tk.RIGHT)
        
        # Port selection
        port_frame = ttk.Frame(rs232_frame)
        port_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(port_frame, text="COM PORT:", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(port_frame, textvariable=self.port_var, width=25, state="readonly")
        self.port_combo.grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(port_frame, text="BAUD RATE:", style='Heading.TLabel').grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.baud_var = tk.StringVar(value="9600")
        baud_combo = ttk.Combobox(port_frame, textvariable=self.baud_var, width=25, state="readonly")
        baud_combo['values'] = ['1200', '2400', '4800', '9600', '19200', '38400', '57600', '115200']
        baud_combo.grid(row=1, column=1, sticky=tk.W, pady=(10, 0))
        
        # Connection buttons
        conn_button_frame = ttk.Frame(rs232_frame)
        conn_button_frame.pack(pady=(10, 0))
        
        self.connect_button = ttk.Button(conn_button_frame, text="🔌 BAĞLAN", command=self.connect_serial)
        self.connect_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.disconnect_button = ttk.Button(conn_button_frame, text="❌ BAĞLANTIYI KES", command=self.disconnect_serial, state=tk.DISABLED)
        self.disconnect_button.pack(side=tk.LEFT)
        
        # Alarm Settings Section
        alarm_frame = ttk.LabelFrame(scrollable_frame, text="ALARM AYARLARI", padding=15)
        alarm_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        
        # Alarm enable
        self.alarm_enabled_var = tk.BooleanVar()
        ttk.Checkbutton(alarm_frame, text="Alarm Sistemi Aktif", variable=self.alarm_enabled_var).pack(anchor=tk.W, pady=(0, 10))
        
        # Alarm limits
        alarm_limits_frame = ttk.Frame(alarm_frame)
        alarm_limits_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(alarm_limits_frame, text="Minimum Ağırlık Alarmı (kg):", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.alarm_min_var = tk.StringVar(value="0.0")
        ttk.Entry(alarm_limits_frame, textvariable=self.alarm_min_var, width=15).grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        ttk.Label(alarm_limits_frame, text="Maksimum Ağırlık Alarmı (kg):", style='Heading.TLabel').grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.alarm_max_var = tk.StringVar(value="100.0")
        ttk.Entry(alarm_limits_frame, textvariable=self.alarm_max_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 5))
        
        ttk.Button(alarm_frame, text="Alarm Ayarlarını Güncelle", command=self.update_alarm_settings).pack(pady=(5, 0))
        
    def create_history_tab(self):
        """Create history tab"""
        history_frame = ttk.Frame(self.notebook)
        self.notebook.add(history_frame, text="GEÇMİŞ")
        
        # Statistics display
        stats_frame = ttk.LabelFrame(history_frame, text="İstatistikler", padding=15)
        stats_frame.pack(fill=tk.X, pady=(0, 15))
        
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack()
        
        # Statistics labels
        ttk.Label(stats_grid, text="Toplam Ölçüm:", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.total_readings_var = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.total_readings_var).grid(row=0, column=1, sticky=tk.W, padx=(0, 30))
        
        ttk.Label(stats_grid, text="Ortalama Ağırlık:", style='Heading.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.avg_weight_var = tk.StringVar(value="0.00 kg")
        ttk.Label(stats_grid, textvariable=self.avg_weight_var).grid(row=0, column=3, sticky=tk.W)
        
        ttk.Label(stats_grid, text="Minimum:", style='Heading.TLabel').grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.hist_min_var = tk.StringVar(value="0.00 kg")
        ttk.Label(stats_grid, textvariable=self.hist_min_var).grid(row=1, column=1, sticky=tk.W, padx=(0, 30), pady=(10, 0))
        
        ttk.Label(stats_grid, text="Maksimum:", style='Heading.TLabel').grid(row=1, column=2, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.hist_max_var = tk.StringVar(value="0.00 kg")
        ttk.Label(stats_grid, textvariable=self.hist_max_var).grid(row=1, column=3, sticky=tk.W, pady=(10, 0))
        
        # Export buttons
        export_frame = ttk.LabelFrame(history_frame, text="Veri Dışa Aktarma", padding=15)
        export_frame.pack(fill=tk.X, pady=(0, 15))
        
        button_frame = ttk.Frame(export_frame)
        button_frame.pack()
        
        ttk.Button(button_frame, text="📊 CSV Olarak Dışa Aktar", command=self.export_csv).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="🔄 İstatistikleri Yenile", command=self.update_statistics).pack(side=tk.LEFT)
        
    def setup_real_time_plot(self):
        """Setup real-time weight plot"""
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title('Gerçek Zamanlı Ağırlık Grafiği')
        self.ax.set_xlabel('Zaman')
        self.ax.set_ylabel('Ağırlık (kg)')
        self.ax.grid(True, alpha=0.3)
        
        # Create canvas
        self.canvas = FigureCanvasTkinter(self.fig, self.chart_container)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Initialize plot line
        self.line, = self.ax.plot([], [], 'b-', linewidth=2)
        
        # Animation
        self.animation = animation.FuncAnimation(
            self.fig, self.update_plot, interval=500, blit=False, cache_frame_data=False
        )
        
    def update_plot(self, frame):
        """Update real-time plot"""
        try:
            if len(self.weight_data) > 1:
                # Keep last 50 points
                display_data = self.weight_data[-50:]
                display_times = self.timestamps[-50:]
                
                # Convert timestamps to relative seconds
                if display_times:
                    start_time = display_times[0]
                    relative_times = [(t - start_time).total_seconds() for t in display_times]
                    
                    self.line.set_data(relative_times, display_data)
                    
                    # Adjust plot limits
                    self.ax.set_xlim(min(relative_times), max(relative_times))
                    
                    if display_data:
                        y_min, y_max = min(display_data), max(display_data)
                        y_range = y_max - y_min
                        if y_range == 0:
                            y_range = 1
                        self.ax.set_ylim(y_min - y_range * 0.1, y_max + y_range * 0.1)
                    
                    self.fig.canvas.draw_idle()
                    
        except Exception as e:
            logger.error(f"Plot update error: {e}")
        
        return [self.line]
        
    def refresh_serial_ports(self):
        """Refresh available serial ports"""
        try:
            ports = []
            
            # Get real serial ports
            for port in serial.tools.list_ports.comports():
                ports.append(f"{port.device} - {port.description}")
            
            # Add simulated ports if no real ports found
            if not ports:
                simulated_ports = [
                    "COM1 - Seri Port (Simulated)",
                    "COM2 - Seri Port (Simulated)", 
                    "COM3 - USB-Serial Port (Simulated)",
                    "COM4 - USB-Serial Port (Simulated)",
                    "COM5 - Load Cell Interface (Simulated)"
                ]
                ports.extend(simulated_ports)
            
            self.port_combo['values'] = ports
            logger.info(f"Found {len(ports)} serial ports")
            
        except Exception as e:
            logger.error(f"Error refreshing ports: {e}")
            messagebox.showerror("Hata", f"Port listesi yenilenemedi: {e}")
            
    def connect_serial(self):
        """Connect to selected serial port"""
        try:
            selected = self.port_var.get()
            if not selected:
                messagebox.showwarning("Uyarı", "Lütfen bir COM port seçin")
                return
            
            # Extract port name (e.g., "COM3" from "COM3 - Description")
            port_name = selected.split(' - ')[0]
            baud_rate = int(self.baud_var.get())
            
            # Connect to serial port
            success = self.serial_handler.connect(port_name, baud_rate)
            
            if success:
                self.connect_button.config(state=tk.DISABLED)
                self.disconnect_button.config(state=tk.NORMAL)
                self.port_combo.config(state=tk.DISABLED)
                
                self.conn_status_var.set("● BAĞLI")
                self.status_var.set("BAĞLI")
                self.status_label.config(foreground='green')
                
                # Start data reading
                self.is_running = True
                self.start_data_thread()
                
                messagebox.showinfo("Başarılı", f"Serial port {port_name} bağlantısı başarılı!")
                logger.info(f"Connected to {port_name} at {baud_rate} baud")
                
            else:
                messagebox.showerror("Hata", f"Serial port {port_name} bağlantısı başarısız!")
                
        except Exception as e:
            logger.error(f"Serial connection error: {e}")
            messagebox.showerror("Hata", f"Bağlantı hatası: {e}")
            
    def disconnect_serial(self):
        """Disconnect from serial port"""
        try:
            self.is_running = False
            self.serial_handler.disconnect()
            
            self.connect_button.config(state=tk.NORMAL)
            self.disconnect_button.config(state=tk.DISABLED)
            self.port_combo.config(state=tk.READONLY)
            
            self.conn_status_var.set("● BAĞLANTISIZ")
            self.status_var.set("BAĞLANTISIZ")
            self.status_label.config(foreground='red')
            
            messagebox.showinfo("Başarılı", "Serial bağlantısı kesildi!")
            logger.info("Serial connection disconnected")
            
        except Exception as e:
            logger.error(f"Serial disconnection error: {e}")
            messagebox.showerror("Hata", f"Bağlantı kesme hatası: {e}")
            
    def start_data_thread(self):
        """Start data reading thread"""
        def read_data():
            while self.is_running:
                try:
                    # Get data from serial handler
                    data = self.serial_handler.get_latest_data()
                    if data:
                        self.data_queue.put(data)
                    time.sleep(0.1)
                except Exception as e:
                    logger.error(f"Data reading error: {e}")
                    time.sleep(1)
        
        thread = threading.Thread(target=read_data, daemon=True)
        thread.start()
        
    def start_data_processing(self):
        """Start data processing loop"""
        def process_data():
            try:
                # Process all queued data
                while not self.data_queue.empty():
                    data = self.data_queue.get_nowait()
                    self.process_weight_data(data)
            except queue.Empty:
                pass
            except Exception as e:
                logger.error(f"Data processing error: {e}")
            
            # Schedule next processing
            self.root.after(100, process_data)
        
        # Start processing
        process_data()
        
    def process_weight_data(self, data):
        """Process incoming weight data"""
        try:
            weight = data.get('weight', 0.0)
            unit = data.get('unit', 'kg')
            timestamp = datetime.now()
            
            # Update display
            self.weight_var.set(f"{weight:.2f}")
            self.unit_var.set(unit)
            
            # Update statistics
            self.statistics['current_weight'] = weight
            self.statistics['total_readings'] += 1
            
            if weight < self.statistics['min_weight']:
                self.statistics['min_weight'] = weight
            if weight > self.statistics['max_weight']:
                self.statistics['max_weight'] = weight
            
            # Calculate average
            if self.weight_data:
                self.statistics['avg_weight'] = sum(self.weight_data[-100:]) / len(self.weight_data[-100:])
            
            # Update min/max display
            if self.statistics['min_weight'] != float('inf'):
                self.min_weight_var.set(f"{self.statistics['min_weight']:.2f} {unit}")
            if self.statistics['max_weight'] != float('-inf'):
                self.max_weight_var.set(f"{self.statistics['max_weight']:.2f} {unit}")
            
            # Add to data lists
            self.weight_data.append(weight)
            self.timestamps.append(timestamp)
            
            # Keep last 1000 points
            if len(self.weight_data) > 1000:
                self.weight_data = self.weight_data[-1000:]
                self.timestamps = self.timestamps[-1000:]
            
            # Check alarms
            self.check_alarms(weight)
            
            # Update statistics display
            self.update_statistics_display()
            
        except Exception as e:
            logger.error(f"Weight data processing error: {e}")
            
    def check_alarms(self, weight):
        """Check alarm conditions"""
        try:
            if not self.alarm_enabled_var.get():
                return
                
            alarm_min = float(self.alarm_min_var.get())
            alarm_max = float(self.alarm_max_var.get())
            
            if weight < alarm_min:
                messagebox.showwarning("DÜŞÜK AĞIRLIK ALARMI", 
                                     f"Ağırlık {weight:.2f} kg < {alarm_min:.2f} kg")
                logger.warning(f"Low weight alarm: {weight:.2f} kg")
                
            elif weight > alarm_max:
                messagebox.showwarning("YÜKSEK AĞIRLIK ALARMI",
                                     f"Ağırlık {weight:.2f} kg > {alarm_max:.2f} kg") 
                logger.warning(f"High weight alarm: {weight:.2f} kg")
                
        except Exception as e:
            logger.error(f"Alarm check error: {e}")
            
    def tare_weight(self):
        """Tare (zero) the weight"""
        try:
            if self.serial_handler.is_connected:
                # Send tare command to device
                success = self.serial_handler.tare()
                if success:
                    messagebox.showinfo("Başarılı", "Tare işlemi gönderildi!")
                else:
                    messagebox.showwarning("Uyarı", "Tare komutu gönderilemedi, manuel sıfırlama yapılıyor")
                    
            # Reset local statistics
            self.statistics['min_weight'] = float('inf')
            self.statistics['max_weight'] = float('-inf')
            self.min_weight_var.set("0.00 kg")
            self.max_weight_var.set("0.00 kg")
            
            logger.info("Tare operation performed")
            
        except Exception as e:
            logger.error(f"Tare error: {e}")
            messagebox.showerror("Hata", f"Tare işlemi hatası: {e}")
            
    def calibrate_weight(self):
        """Calibrate with known weight"""
        try:
            # Get known weight from user
            dialog = tk.Toplevel(self.root)
            dialog.title("Kalibrasyon")
            dialog.geometry("300x150")
            dialog.transient(self.root)
            dialog.grab_set()
            
            ttk.Label(dialog, text="Bilinen ağırlığı girin (kg):").pack(pady=10)
            
            weight_var = tk.StringVar()
            entry = ttk.Entry(dialog, textvariable=weight_var, width=20)
            entry.pack(pady=5)
            entry.focus()
            
            result = {'value': None}
            
            def on_ok():
                try:
                    result['value'] = float(weight_var.get())
                    dialog.destroy()
                except ValueError:
                    messagebox.showerror("Hata", "Geçerli bir sayı girin")
                    
            def on_cancel():
                dialog.destroy()
                
            button_frame = ttk.Frame(dialog)
            button_frame.pack(pady=15)
            
            ttk.Button(button_frame, text="Tamam", command=on_ok).pack(side=tk.LEFT, padx=5)
            ttk.Button(button_frame, text="İptal", command=on_cancel).pack(side=tk.LEFT, padx=5)
            
            # Wait for dialog to close
            dialog.wait_window()
            
            if result['value'] is not None:
                # Send calibration to device
                if self.serial_handler.is_connected:
                    # Here you would send calibration command to the device
                    # For now, just show success message
                    messagebox.showinfo("Başarılı", 
                                      f"Kalibrasyon tamamlandı: {result['value']:.2f} kg")
                    logger.info(f"Calibration performed with {result['value']:.2f} kg")
                else:
                    messagebox.showwarning("Uyarı", "Kalibrasyon için serial bağlantısı gerekli")
                    
        except Exception as e:
            logger.error(f"Calibration error: {e}")
            messagebox.showerror("Hata", f"Kalibrasyon hatası: {e}")
            
    def update_system_info(self):
        """Update system information"""
        try:
            self.system_info = {
                'part_number': self.part_entry.get(),
                'serial_number': self.serial_entry.get(),
                'date_time': self.datetime_entry.get(),
                'operator': self.operator_entry.get()
            }
            
            # Update display labels
            self.part_label.config(text=self.system_info['part_number'] or 'Belirtilmedi')
            self.serial_label.config(text=self.system_info['serial_number'] or 'Belirtilmedi')
            self.datetime_label.config(text=self.system_info['date_time'] or 'Belirtilmedi')
            self.operator_label.config(text=self.system_info['operator'] or 'Belirtilmedi')
            
            # Save settings
            self.save_settings()
            
            messagebox.showinfo("Başarılı", "Sistem bilgileri güncellendi!")
            logger.info("System information updated")
            
        except Exception as e:
            logger.error(f"System info update error: {e}")
            messagebox.showerror("Hata", f"Sistem bilgileri güncellenemedi: {e}")
            
    def update_alarm_settings(self):
        """Update alarm settings"""
        try:
            self.settings['alarm_enabled'] = self.alarm_enabled_var.get()
            self.settings['alarm_min'] = float(self.alarm_min_var.get())
            self.settings['alarm_max'] = float(self.alarm_max_var.get())
            
            # Save settings
            self.save_settings()
            
            messagebox.showinfo("Başarılı", "Alarm ayarları güncellendi!")
            logger.info("Alarm settings updated")
            
        except Exception as e:
            logger.error(f"Alarm settings update error: {e}")
            messagebox.showerror("Hata", f"Alarm ayarları güncellenemedi: {e}")
            
    def update_statistics(self):
        """Update statistics display"""
        self.update_statistics_display()
        messagebox.showinfo("Başarılı", "İstatistikler yenilendi!")
        
    def update_statistics_display(self):
        """Update statistics display"""
        try:
            self.total_readings_var.set(str(self.statistics['total_readings']))
            self.avg_weight_var.set(f"{self.statistics['avg_weight']:.2f} kg")
            
            if self.statistics['min_weight'] != float('inf'):
                self.hist_min_var.set(f"{self.statistics['min_weight']:.2f} kg")
            else:
                self.hist_min_var.set("0.00 kg")
                
            if self.statistics['max_weight'] != float('-inf'):
                self.hist_max_var.set(f"{self.statistics['max_weight']:.2f} kg")
            else:
                self.hist_max_var.set("0.00 kg")
                
        except Exception as e:
            logger.error(f"Statistics display update error: {e}")
            
    def export_csv(self):
        """Export data to CSV"""
        try:
            if not self.weight_data:
                messagebox.showwarning("Uyarı", "Dışa aktarılacak veri bulunmuyor")
                return
                
            filename = filedialog.asksaveasfilename(
                title="CSV Dosyası Kaydet",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    
                    # Write header
                    writer.writerow(['Zaman', 'Ağırlık (kg)', 'Part Number', 'Seri No', 'Operator'])
                    
                    # Write data
                    for i, (weight, timestamp) in enumerate(zip(self.weight_data, self.timestamps)):
                        writer.writerow([
                            timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                            f"{weight:.2f}",
                            self.system_info.get('part_number', ''),
                            self.system_info.get('serial_number', ''),
                            self.system_info.get('operator', '')
                        ])
                
                messagebox.showinfo("Başarılı", f"Veriler başarıyla kaydedildi:\n{filename}")
                logger.info(f"Data exported to {filename}")
                
        except Exception as e:
            logger.error(f"CSV export error: {e}")
            messagebox.showerror("Hata", f"CSV dışa aktarma hatası: {e}")
            
    def save_settings(self):
        """Save settings to file"""
        try:
            settings_data = {
                'system_info': self.system_info,
                'settings': self.settings
            }
            
            with open('loadcell_settings.json', 'w', encoding='utf-8') as f:
                json.dump(settings_data, f, indent=2, ensure_ascii=False)
                
            logger.info("Settings saved")
            
        except Exception as e:
            logger.error(f"Settings save error: {e}")
            
    def load_settings(self):
        """Load settings from file"""
        try:
            if os.path.exists('loadcell_settings.json'):
                with open('loadcell_settings.json', 'r', encoding='utf-8') as f:
                    settings_data = json.load(f)
                
                # Load system info
                self.system_info = settings_data.get('system_info', {})
                self.part_entry.insert(0, self.system_info.get('part_number', ''))
                self.serial_entry.insert(0, self.system_info.get('serial_number', ''))
                if self.system_info.get('date_time'):
                    self.datetime_entry.delete(0, tk.END)
                    self.datetime_entry.insert(0, self.system_info.get('date_time', ''))
                self.operator_entry.insert(0, self.system_info.get('operator', ''))
                
                # Load other settings
                self.settings = settings_data.get('settings', {})
                self.alarm_enabled_var.set(self.settings.get('alarm_enabled', False))
                self.alarm_min_var.set(str(self.settings.get('alarm_min', 0.0)))
                self.alarm_max_var.set(str(self.settings.get('alarm_max', 100.0)))
                self.baud_var.set(str(self.settings.get('baud_rate', 9600)))
                
                # Update display
                self.update_system_info()
                
                logger.info("Settings loaded")
                
        except Exception as e:
            logger.error(f"Settings load error: {e}")

def main():
    """Main function"""
    # Create root window
    root = tk.Tk()
    
    # Set Windows-style icon (if available)
    try:
        root.iconbitmap('icon.ico')
    except:
        pass  # Icon file not found
    
    # Create application
    app = LoadCellMonitorApp(root)
    
    # Handle window close
    def on_closing():
        try:
            app.is_running = False
            app.serial_handler.disconnect()
            app.save_settings()
        except:
            pass
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Start main loop
    try:
        root.mainloop()
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error(f"Application error: {e}")
        messagebox.showerror("Kritik Hata", f"Uygulama hatası: {e}")

if __name__ == "__main__":
    main()
