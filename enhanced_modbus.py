"""
Enhanced Modbus Communication Module for XY6020L and DPS Power Supplies
Improved error handling, logging, and type safety
"""

import minimalmodbus
import serial
import time
import logging
from typing import Optional, List, Union, Tuple
from dataclasses import dataclass
from device_registry import DeviceModel, DeviceRegistry, RegisterMap, DeviceSpecs

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ConnectionConfig:
    """Modbus connection configuration"""
    port: str
    slave_address: int = 1
    baudrate: int = 115200
    bytesize: int = 8
    parity: str = 'N'
    stopbits: int = 1
    timeout: float = 0.5
    mode: str = 'RTU'

class ModbusError(Exception):
    """Custom exception for Modbus communication errors"""
    pass

class EnhancedModbusDevice:
    """Enhanced Modbus communication with better error handling and logging"""
    
    def __init__(self, config: ConnectionConfig):
        self.config = config
        self.instrument = None
        self.is_connected = False
        self._setup_instrument()
    
    def _setup_instrument(self):
        """Setup Modbus instrument with configuration"""
        try:
            self.instrument = minimalmodbus.Instrument(
                self.config.port, 
                self.config.slave_address
            )
            
            # Configure serial parameters
            self.instrument.serial.baudrate = self.config.baudrate
            self.instrument.serial.bytesize = self.config.bytesize
            self.instrument.serial.parity = self.config.parity
            self.instrument.serial.stopbits = self.config.stopbits
            self.instrument.serial.timeout = self.config.timeout
            
            # Set Modbus mode
            if self.config.mode.upper() == 'RTU':
                self.instrument.mode = minimalmodbus.MODE_RTU
            else:
                self.instrument.mode = minimalmodbus.MODE_ASCII
                
            logger.info(f"Modbus instrument configured for {self.config.port}")
            
        except Exception as e:
            logger.error(f"Failed to setup Modbus instrument: {e}")
            raise ModbusError(f"Instrument setup failed: {e}")
    
    def connect(self) -> bool:
        """Test connection to device"""
        try:
            # Try to read a register to test connection
            self.read_register(0x0B, 0)  # Try to read model register
            self.is_connected = True
            logger.info(f"Successfully connected to device on {self.config.port}")
            return True
        except Exception as e:
            self.is_connected = False
            logger.warning(f"Connection test failed on {self.config.port}: {e}")
            return False
    
    def disconnect(self):
        """Close the connection"""
        if self.instrument and self.instrument.serial.is_open:
            self.instrument.serial.close()
            self.is_connected = False
            logger.info(f"Disconnected from {self.config.port}")
    
    def read_register(self, address: int, decimal_places: int) -> float:
        """Read single register with error handling"""
        if not self.is_connected:
            raise ModbusError("Device not connected")
            
        try:
            value = self.instrument.read_register(address, decimal_places)
            logger.debug(f"Read register {address:#04x}: {value}")
            return value
        except Exception as e:
            logger.error(f"Failed to read register {address:#04x}: {e}")
            raise ModbusError(f"Register read failed: {e}")
    
    def write_register(self, address: int, value: float, decimal_places: int):
        """Write single register with error handling"""
        if not self.is_connected:
            raise ModbusError("Device not connected")
            
        try:
            self.instrument.write_register(address, value, decimal_places)
            logger.debug(f"Wrote register {address:#04x}: {value}")
        except Exception as e:
            logger.error(f"Failed to write register {address:#04x}: {e}")
            raise ModbusError(f"Register write failed: {e}")
    
    def read_registers(self, start_address: int, count: int) -> List[int]:
        """Read multiple registers with error handling"""
        if not self.is_connected:
            raise ModbusError("Device not connected")
            
        try:
            values = self.instrument.read_registers(start_address, count)
            logger.debug(f"Read {count} registers from {start_address:#04x}: {values}")
            return values
        except Exception as e:
            logger.error(f"Failed to read {count} registers from {start_address:#04x}: {e}")
            raise ModbusError(f"Multiple register read failed: {e}")
    
    def write_registers(self, start_address: int, values: List[Union[int, float]]):
        """Write multiple registers with error handling"""
        if not self.is_connected:
            raise ModbusError("Device not connected")
            
        try:
            self.instrument.write_registers(start_address, values)
            logger.debug(f"Wrote registers from {start_address:#04x}: {values}")
        except Exception as e:
            logger.error(f"Failed to write registers from {start_address:#04x}: {e}")
            raise ModbusError(f"Multiple register write failed: {e}")

class PowerSupplyController:
    """High-level power supply controller with device-specific functionality"""
    
    def __init__(self, device_model: DeviceModel, connection_config: ConnectionConfig):
        self.device_model = device_model
        self.device_specs = DeviceRegistry.get_device_specs(device_model)
        self.register_map = DeviceRegistry.get_register_map(device_model)
        self.modbus = EnhancedModbusDevice(connection_config)
        
        if not self.device_specs or not self.register_map:
            raise ValueError(f"Unsupported device model: {device_model}")
    
    def connect(self) -> bool:
        """Connect and verify device compatibility"""
        if not self.modbus.connect():
            return False
            
        # Verify device model if possible
        try:
            model_id = self.read_model_id()
            detected_model = DeviceRegistry.detect_device_model(model_id)
            if detected_model != self.device_model:
                logger.warning(f"Model mismatch: expected {self.device_model}, detected {detected_model}")
        except Exception as e:
            logger.warning(f"Could not verify device model: {e}")
            
        return True
    
    def disconnect(self):
        """Safely disconnect from device"""
        try:
            # Turn off output for safety
            self.set_output_enable(False)
        except Exception as e:
            logger.warning(f"Could not disable output during disconnect: {e}")
        finally:
            self.modbus.disconnect()
    
    def _validate_voltage(self, voltage: float) -> float:
        """Validate and clamp voltage to safe limits"""
        if voltage < 0:
            voltage = 0.0
        elif voltage > self.device_specs.max_voltage:
            voltage = self.device_specs.max_voltage
            logger.warning(f"Voltage clamped to maximum: {voltage}V")
        return voltage
    
    def _validate_current(self, current: float) -> float:
        """Validate and clamp current to safe limits"""
        if current < 0:
            current = 0.0
        elif current > self.device_specs.max_current:
            current = self.device_specs.max_current
            logger.warning(f"Current clamped to maximum: {current}A")
        return current
    
    # Voltage Control
    def set_voltage(self, voltage: float):
        """Set output voltage setpoint"""
        voltage = self._validate_voltage(voltage)
        self.modbus.write_register(
            self.register_map.voltage_set, 
            voltage, 
            self.device_specs.voltage_resolution
        )
        logger.info(f"Set voltage: {voltage}V")
    
    def get_voltage_setpoint(self) -> float:
        """Get voltage setpoint"""
        return self.modbus.read_register(
            self.register_map.voltage_set,
            self.device_specs.voltage_resolution
        )
    
    def get_voltage_actual(self) -> float:
        """Get actual output voltage"""
        return self.modbus.read_register(
            self.register_map.voltage_read,
            self.device_specs.voltage_resolution
        )
    
    # Current Control
    def set_current(self, current: float):
        """Set current limit"""
        current = self._validate_current(current)
        self.modbus.write_register(
            self.register_map.current_set,
            current,
            self.device_specs.current_resolution
        )
        logger.info(f"Set current: {current}A")
    
    def get_current_setpoint(self) -> float:
        """Get current setpoint"""
        return self.modbus.read_register(
            self.register_map.current_set,
            self.device_specs.current_resolution
        )
    
    def get_current_actual(self) -> float:
        """Get actual output current"""
        return self.modbus.read_register(
            self.register_map.current_read,
            self.device_specs.current_resolution
        )
    
    # Power and Status
    def get_power(self) -> float:
        """Get output power"""
        return self.modbus.read_register(
            self.register_map.power_read,
            self.device_specs.power_resolution
        )
    
    def get_input_voltage(self) -> float:
        """Get input voltage"""
        return self.modbus.read_register(
            self.register_map.voltage_in,
            self.device_specs.voltage_resolution
        )
    
    def set_output_enable(self, enable: bool):
        """Enable/disable output"""
        value = 1 if enable else 0
        self.modbus.write_register(self.register_map.output_enable, value, 0)
        logger.info(f"Output {'enabled' if enable else 'disabled'}")
    
    def get_output_enable(self) -> bool:
        """Get output enable status"""
        return bool(self.modbus.read_register(self.register_map.output_enable, 0))
    
    def get_cv_cc_mode(self) -> str:
        """Get constant voltage/current mode"""
        mode = self.modbus.read_register(self.register_map.cv_cc_mode, 0)
        return "CV" if mode == 0 else "CC"
    
    def read_model_id(self) -> int:
        """Read device model ID"""
        return int(self.modbus.read_register(self.register_map.model_id, 0))
    
    def read_firmware_version(self) -> int:
        """Read firmware version"""
        return int(self.modbus.read_register(self.register_map.firmware_version, 0))
    
    # XY6020L specific features
    def set_ovp_threshold(self, voltage: float):
        """Set over-voltage protection threshold (XY6020L)"""
        if not hasattr(self.register_map, 'ovp_threshold') or self.register_map.ovp_threshold is None:
            raise NotImplementedError("OVP not supported on this device")
        
        voltage = self._validate_voltage(voltage)
        self.modbus.write_register(
            self.register_map.ovp_threshold,
            voltage,
            self.device_specs.voltage_resolution
        )
        logger.info(f"Set OVP threshold: {voltage}V")
    
    def set_ocp_threshold(self, current: float):
        """Set over-current protection threshold (XY6020L)"""
        if not hasattr(self.register_map, 'ocp_threshold') or self.register_map.ocp_threshold is None:
            raise NotImplementedError("OCP not supported on this device")
        
        current = self._validate_current(current)
        self.modbus.write_register(
            self.register_map.ocp_threshold,
            current,
            self.device_specs.current_resolution
        )
        logger.info(f"Set OCP threshold: {current}A")
    
    def get_temperature(self) -> Optional[float]:
        """Get internal temperature (XY6020L)"""
        if not hasattr(self.register_map, 'temperature') or self.register_map.temperature is None:
            return None
        
        try:
            return self.modbus.read_register(self.register_map.temperature, 1)
        except Exception as e:
            logger.warning(f"Could not read temperature: {e}")
            return None
    
    def read_all_parameters(self) -> dict:
        """Read all available parameters"""
        try:
            data = {
                'voltage_setpoint': self.get_voltage_setpoint(),
                'current_setpoint': self.get_current_setpoint(),
                'voltage_actual': self.get_voltage_actual(),
                'current_actual': self.get_current_actual(),
                'power': self.get_power(),
                'input_voltage': self.get_input_voltage(),
                'output_enabled': self.get_output_enable(),
                'cv_cc_mode': self.get_cv_cc_mode(),
                'timestamp': time.time()
            }
            
            # Add temperature if available
            temp = self.get_temperature()
            if temp is not None:
                data['temperature'] = temp
                
            return data
        except Exception as e:
            logger.error(f"Failed to read all parameters: {e}")
            raise ModbusError(f"Bulk read failed: {e}")
