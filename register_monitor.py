"""
Register Monitor Module for Power Supply Debugging
Displays all registers with names and raw data in human-readable format
Supports both DPS5020 and XY6020L register maps
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                            QTableWidgetItem, QHeaderView, QComboBox, QLabel, 
                            QPushButton, QCheckBox, QSplitter, QTextEdit)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont, QColor
import traceback

class RegisterMap:
    """Defines register maps for different power supply models"""
    
    # DPS5020 Register Map
    DPS5020_REGISTERS = {
        # Core Registers (0000H-000CH)
        0x0000: {"name": "U-SET", "description": "Voltage setting", "unit": "V", "decimals": 2, "rw": "R/W"},
        0x0001: {"name": "I-SET", "description": "Current setting", "unit": "A", "decimals": 2, "rw": "R/W"},
        0x0002: {"name": "UOUT", "description": "Output voltage display", "unit": "V", "decimals": 2, "rw": "R"},
        0x0003: {"name": "IOUT", "description": "Output current display", "unit": "A", "decimals": 2, "rw": "R"},
        0x0004: {"name": "POWER", "description": "Output power display", "unit": "W", "decimals": 2, "rw": "R"},
        0x0005: {"name": "UIN", "description": "Input voltage display", "unit": "V", "decimals": 2, "rw": "R"},
        0x0006: {"name": "LOCK", "description": "Key lock", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0007: {"name": "PROTECT", "description": "Protection status", "unit": "-", "decimals": 0, "rw": "R"},
        0x0008: {"name": "CVCC", "description": "CV/CC status", "unit": "-", "decimals": 0, "rw": "R"},
        0x0009: {"name": "ONOFF", "description": "Output switch", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x000A: {"name": "B_LED", "description": "Backlight brightness", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x000B: {"name": "MODEL", "description": "Product model", "unit": "-", "decimals": 0, "rw": "R"},
        0x000C: {"name": "VERSION", "description": "Firmware version", "unit": "-", "decimals": 0, "rw": "R"},
        
        # Special Register
        0x0023: {"name": "EXTRACT_M", "description": "Memory set recall", "unit": "-", "decimals": 0, "rw": "W"},
        
        # Memory Set M0 (0050H-0057H)
        0x0050: {"name": "M0_U-SET", "description": "M0 Voltage setting", "unit": "V", "decimals": 2, "rw": "R/W"},
        0x0051: {"name": "M0_I-SET", "description": "M0 Current setting", "unit": "A", "decimals": 3, "rw": "R/W"},
        0x0052: {"name": "M0_S-OVP", "description": "M0 Over-voltage protection", "unit": "V", "decimals": 2, "rw": "R/W"},
        0x0053: {"name": "M0_S-OCP", "description": "M0 Over-current protection", "unit": "A", "decimals": 3, "rw": "R/W"},
        0x0054: {"name": "M0_S-OPP", "description": "M0 Over-power protection", "unit": "W", "decimals": 2, "rw": "R/W"},
        0x0055: {"name": "M0_B-LED", "description": "M0 Backlight brightness", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0056: {"name": "M0_M-PRE", "description": "M0 Data update output", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0057: {"name": "M0_S-INI", "description": "M0 Power output switch", "unit": "-", "decimals": 2, "rw": "R/W"},
    }
    
    # XY6020L Register Map (Extended)
    XY6020L_REGISTERS = {
        # Core Control & Readings (0000H-000CH)
        0x0000: {"name": "V-SET", "description": "Voltage setpoint", "unit": "V", "decimals": 2, "rw": "R/W"},
        0x0001: {"name": "I-SET", "description": "Current setpoint", "unit": "A", "decimals": 2, "rw": "R/W"},
        0x0002: {"name": "V-OUT", "description": "Output voltage reading", "unit": "V", "decimals": 2, "rw": "R"},
        0x0003: {"name": "I-OUT", "description": "Output current reading", "unit": "A", "decimals": 2, "rw": "R"},
        0x0004: {"name": "P-OUT", "description": "Output power reading", "unit": "W", "decimals": 2, "rw": "R"},
        0x0005: {"name": "V-IN", "description": "Input voltage reading", "unit": "V", "decimals": 2, "rw": "R"},
        
        # Accumulators (0006H-0009H)
        0x0006: {"name": "MAH-L", "description": "mAh accumulator (low)", "unit": "mAh", "decimals": 0, "rw": "R"},
        0x0007: {"name": "MAH-H", "description": "mAh accumulator (high)", "unit": "mAh", "decimals": 0, "rw": "R"},
        0x0008: {"name": "MWH-L", "description": "mWh accumulator (low)", "unit": "mWh", "decimals": 0, "rw": "R"},
        0x0009: {"name": "MWH-H", "description": "mWh accumulator (high)", "unit": "mWh", "decimals": 0, "rw": "R"},
        
        # Timing (000AH-000CH)
        0x000A: {"name": "OUT-H", "description": "Output on-time hours", "unit": "h", "decimals": 0, "rw": "R"},
        0x000B: {"name": "OUT-M", "description": "Output on-time minutes", "unit": "m", "decimals": 0, "rw": "R"},
        0x000C: {"name": "OUT-S", "description": "Output on-time seconds", "unit": "s", "decimals": 0, "rw": "R"},
        
        # Temperature & Status (000DH-0012H)
        0x000D: {"name": "T-IN", "description": "Internal temperature", "unit": "°C", "decimals": 0, "rw": "R"},
        0x000E: {"name": "T-EX", "description": "External temperature", "unit": "°C", "decimals": 0, "rw": "R"},
        0x000F: {"name": "LOCK", "description": "Key lock status", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0010: {"name": "PROTECT", "description": "Protection status", "unit": "-", "decimals": 0, "rw": "R"},
        0x0011: {"name": "CVCC", "description": "CV/CC mode", "unit": "-", "decimals": 0, "rw": "R"},
        0x0012: {"name": "ONOFF", "description": "Output enable", "unit": "-", "decimals": 0, "rw": "R/W"},
        
        # Display & Settings (0013H-0015H)
        0x0013: {"name": "F-C", "description": "Temperature format (°C/°F)", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0014: {"name": "B-LED", "description": "Backlight brightness", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0015: {"name": "SLEEP", "description": "Display sleep timer", "unit": "min", "decimals": 0, "rw": "R/W"},
        
        # Product Info (0016H-0017H)
        0x0016: {"name": "DEVICE", "description": "Product ID", "unit": "-", "decimals": 0, "rw": "R"},
        0x0017: {"name": "VERSION", "description": "Firmware version", "unit": "-", "decimals": 1, "rw": "R"},
        
        # Communication (0018H-0019H)
        0x0018: {"name": "SLAVE-ADD", "description": "Slave address", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x0019: {"name": "BAUDRATE", "description": "Baud rate setting", "unit": "-", "decimals": 0, "rw": "R/W"},
        
        # Advanced Settings (001AH-001EH)
        0x001A: {"name": "T-OFFSET-IN", "description": "Internal temp offset", "unit": "°C", "decimals": 0, "rw": "R/W"},
        0x001B: {"name": "T-OFFSET-EX", "description": "External temp offset", "unit": "°C", "decimals": 0, "rw": "R/W"},
        0x001C: {"name": "BUZZER", "description": "Buzzer control", "unit": "-", "decimals": 0, "rw": "R/W"},
        0x001D: {"name": "EXTRACT-M", "description": "Memory set selection", "unit": "-", "decimals": 0, "rw": "W"},
        0x001E: {"name": "DEVICE-ST", "description": "Device status", "unit": "-", "decimals": 0, "rw": "R/W"},
        
        # Memory Set M0 (0050H+)
        0x0050: {"name": "M0_V-SET", "description": "M0 Voltage setting", "unit": "V", "decimals": 2, "rw": "R/W"},
        0x0051: {"name": "M0_I-SET", "description": "M0 Current setting", "unit": "A", "decimals": 2, "rw": "R/W"},
        # ... (additional memory set registers would continue)
    }

    @classmethod
    def get_register_info(cls, device_type, address):
        """Get register information for a specific device and address"""
        if device_type == "DPS5020":
            return cls.DPS5020_REGISTERS.get(address, {"name": f"UNK_{address:04X}", "description": "Unknown register", "unit": "-", "decimals": 0, "rw": "?"})
        elif device_type == "XY6020L":
            return cls.XY6020L_REGISTERS.get(address, {"name": f"UNK_{address:04X}", "description": "Unknown register", "unit": "-", "decimals": 0, "rw": "?"})
        else:
            return {"name": f"REG_{address:04X}", "description": "Unknown register", "unit": "-", "decimals": 0, "rw": "?"}

    @classmethod
    def get_all_registers(cls, device_type):
        """Get all registers for a device type"""
        if device_type == "DPS5020":
            return cls.DPS5020_REGISTERS
        elif device_type == "XY6020L":
            return cls.XY6020L_REGISTERS
        else:
            return {}

class RegisterMonitorWidget(QWidget):
    """Widget for monitoring and displaying all power supply registers"""
    
    def __init__(self, dps_device=None):
        super().__init__()
        self.dps_device = dps_device
        self.device_type = "DPS5020"  # Default
        self.auto_refresh = False
        self.setup_ui()
        self.setup_timer()
        
    def setup_ui(self):
        """Setup the user interface"""
        layout = QVBoxLayout()
        
        # Control panel
        control_layout = QHBoxLayout()
        
        # Device type selector
        control_layout.addWidget(QLabel("Device Type:"))
        self.device_combo = QComboBox()
        self.device_combo.addItems(["DPS5020", "XY6020L"])
        self.device_combo.currentTextChanged.connect(self.on_device_changed)
        control_layout.addWidget(self.device_combo)
        
        # Auto refresh checkbox
        self.auto_refresh_checkbox = QCheckBox("Auto Refresh (1s)")
        self.auto_refresh_checkbox.stateChanged.connect(self.toggle_auto_refresh)
        control_layout.addWidget(self.auto_refresh_checkbox)
        
        # Manual refresh button
        self.refresh_button = QPushButton("Refresh Now")
        self.refresh_button.clicked.connect(self.refresh_registers)
        control_layout.addWidget(self.refresh_button)
        
        # Clear button
        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self.clear_table)
        control_layout.addWidget(self.clear_button)
        
        control_layout.addStretch()
        layout.addLayout(control_layout)
        
        # Splitter for table and log
        splitter = QSplitter(Qt.Vertical)
        
        # Register table
        self.table = QTableWidget()
        self.setup_table()
        splitter.addWidget(self.table)
        
        # Log area
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(100)
        self.log_text.setFont(QFont("Consolas", 9))
        self.log_text.setPlaceholderText("Register read/write log will appear here...")
        splitter.addWidget(self.log_text)
        
        splitter.setSizes([300, 100])
        layout.addWidget(splitter)
        
        self.setLayout(layout)
        
    def setup_table(self):
        """Setup the register table"""
        headers = ["Address", "Name", "Description", "Raw Value", "Formatted", "Unit", "R/W", "Status"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        
        # Set column widths
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)  # Address
        header.setSectionResizeMode(1, QHeaderView.Fixed)  # Name
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Description
        header.setSectionResizeMode(3, QHeaderView.Fixed)  # Raw Value
        header.setSectionResizeMode(4, QHeaderView.Fixed)  # Formatted
        header.setSectionResizeMode(5, QHeaderView.Fixed)  # Unit
        header.setSectionResizeMode(6, QHeaderView.Fixed)  # R/W
        header.setSectionResizeMode(7, QHeaderView.Fixed)  # Status
        
        self.table.setColumnWidth(0, 70)   # Address
        self.table.setColumnWidth(1, 120)  # Name
        self.table.setColumnWidth(3, 80)   # Raw Value
        self.table.setColumnWidth(4, 80)   # Formatted
        self.table.setColumnWidth(5, 50)   # Unit
        self.table.setColumnWidth(6, 50)   # R/W
        self.table.setColumnWidth(7, 80)   # Status
        
        # Set font
        self.table.setFont(QFont("Consolas", 9))
        
    def setup_timer(self):
        """Setup auto-refresh timer"""
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_registers)
        
    def on_device_changed(self, device_type):
        """Handle device type change"""
        self.device_type = device_type
        self.populate_register_list()
        self.log(f"Switched to {device_type} register map")
        
    def toggle_auto_refresh(self, state):
        """Toggle auto refresh"""
        self.auto_refresh = state == Qt.Checked
        if self.auto_refresh:
            self.refresh_timer.start(1000)  # 1 second
            self.log("Auto refresh enabled (1s interval)")
        else:
            self.refresh_timer.stop()
            self.log("Auto refresh disabled")
            
    def populate_register_list(self):
        """Populate the table with register list for current device"""
        registers = RegisterMap.get_all_registers(self.device_type)
        
        self.table.setRowCount(len(registers))
        
        for row, (address, info) in enumerate(sorted(registers.items())):
            # Address
            self.table.setItem(row, 0, QTableWidgetItem(f"0x{address:04X}"))
            
            # Name
            self.table.setItem(row, 1, QTableWidgetItem(info["name"]))
            
            # Description
            self.table.setItem(row, 2, QTableWidgetItem(info["description"]))
            
            # Raw Value (initially empty)
            self.table.setItem(row, 3, QTableWidgetItem("-"))
            
            # Formatted Value (initially empty)
            self.table.setItem(row, 4, QTableWidgetItem("-"))
            
            # Unit
            self.table.setItem(row, 5, QTableWidgetItem(info["unit"]))
            
            # R/W
            self.table.setItem(row, 6, QTableWidgetItem(info["rw"]))
            
            # Status (initially empty)
            status_item = QTableWidgetItem("Not Read")
            status_item.setBackground(QColor(240, 240, 240))
            self.table.setItem(row, 7, status_item)
            
    def refresh_registers(self):
        """Refresh all register values"""
        if not self.dps_device:
            self.log("ERROR: No DPS device connected")
            return
            
        if not hasattr(self.dps_device, 'serial_data'):
            self.log("ERROR: DPS device not properly initialized")
            return
            
        self.log(f"Reading {self.device_type} registers...")
        
        # Get current register list
        registers = RegisterMap.get_all_registers(self.device_type)
        
        success_count = 0
        error_count = 0
        
        for row in range(self.table.rowCount()):
            address_item = self.table.item(row, 0)
            if not address_item:
                continue
                
            try:
                # Parse address
                address_str = address_item.text()
                address = int(address_str, 16)
                
                # Get register info
                reg_info = RegisterMap.get_register_info(self.device_type, address)
                
                # Skip write-only registers for reading
                if reg_info["rw"] == "W":
                    status_item = QTableWidgetItem("Write Only")
                    status_item.setBackground(QColor(255, 255, 200))
                    self.table.setItem(row, 7, status_item)
                    continue
                
                # Read register value
                raw_value = self.dps_device.serial_data.read(address, 0)  # Read as integer first
                
                # Update raw value
                self.table.setItem(row, 3, QTableWidgetItem(str(raw_value)))
                
                # Format value according to decimal places
                decimals = reg_info["decimals"]
                if decimals > 0:
                    formatted_value = raw_value / (10 ** decimals)
                    self.table.setItem(row, 4, QTableWidgetItem(f"{formatted_value:.{decimals}f}"))
                else:
                    # Special formatting for certain registers
                    formatted_value = self.format_special_register(address, raw_value)
                    self.table.setItem(row, 4, QTableWidgetItem(str(formatted_value)))
                
                # Update status
                status_item = QTableWidgetItem("OK")
                status_item.setBackground(QColor(200, 255, 200))
                self.table.setItem(row, 7, status_item)
                
                success_count += 1
                
            except Exception as e:
                # Update status with error
                status_item = QTableWidgetItem("ERROR")
                status_item.setBackground(QColor(255, 200, 200))
                self.table.setItem(row, 7, status_item)
                
                # Clear values on error
                self.table.setItem(row, 3, QTableWidgetItem("-"))
                self.table.setItem(row, 4, QTableWidgetItem("-"))
                
                error_count += 1
                
        self.log(f"Read complete: {success_count} success, {error_count} errors")
        
    def format_special_register(self, address, raw_value):
        """Format special registers with human-readable values"""
        # Protection status
        if address in [0x0007, 0x0010]:  # PROTECT register
            protect_codes = {0: "Normal", 1: "OVP", 2: "OCP", 3: "OPP", 4: "OTP", 5: "SCP"}
            return protect_codes.get(raw_value, f"Code_{raw_value}")
            
        # CV/CC status
        elif address in [0x0008, 0x0011]:  # CVCC register
            return "CV" if raw_value == 0 else "CC"
            
        # Lock status
        elif address in [0x0006, 0x000F]:  # LOCK register
            return "Unlocked" if raw_value == 0 else "Locked"
            
        # On/Off status
        elif address in [0x0009, 0x0012]:  # ONOFF register
            return "OFF" if raw_value == 0 else "ON"
            
        # Model number (hex display)
        elif address in [0x000B, 0x0016]:  # MODEL/DEVICE register
            return f"0x{raw_value:04X}"
            
        # Default: return as integer
        else:
            return raw_value
            
    def clear_table(self):
        """Clear all register values"""
        for row in range(self.table.rowCount()):
            self.table.setItem(row, 3, QTableWidgetItem("-"))
            self.table.setItem(row, 4, QTableWidgetItem("-"))
            status_item = QTableWidgetItem("Cleared")
            status_item.setBackground(QColor(240, 240, 240))
            self.table.setItem(row, 7, status_item)
        self.log("Register table cleared")
        
    def set_dps_device(self, dps_device):
        """Set the DPS device for communication"""
        self.dps_device = dps_device
        if dps_device:
            self.log("DPS device connected to register monitor")
        else:
            self.log("DPS device disconnected from register monitor")
            
    def log(self, message):
        """Add message to log"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        
        # Keep log size manageable
        if self.log_text.document().lineCount() > 100:
            cursor = self.log_text.textCursor()
            cursor.movePosition(cursor.Start)
            cursor.movePosition(cursor.Down, cursor.KeepAnchor, 20)
            cursor.removeSelectedText()
