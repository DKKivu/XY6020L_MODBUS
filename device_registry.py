"""
Device Registry for XY6020L and other DPS Power Supply Models
Centralizes device-specific configurations and register mappings
"""

from dataclasses import dataclass
from typing import Dict, Tuple
from enum import Enum

class DeviceModel(Enum):
    XY6015L = "XY6015L"
    XY6020L = "XY6020L"
    DPS5005 = "DPS5005"
    DPS3005 = "DPS3005"

@dataclass
class RegisterMap:
    """Modbus register mapping for device functions"""
    voltage_set: int
    current_set: int
    voltage_read: int
    current_read: int
    power_read: int
    voltage_in: int
    output_enable: int
    lock: int
    protection_status: int
    cv_cc_mode: int
    model_id: int
    firmware_version: int
    # XY6020L specific registers
    ovp_threshold: int = None
    ocp_threshold: int = None
    opp_threshold: int = None
    temperature: int = None
    
@dataclass
class DeviceSpecs:
    """Device specifications and limits"""
    max_voltage: float
    max_current: float
    max_power: float
    voltage_resolution: int  # decimal places
    current_resolution: int
    power_resolution: int
    modbus_address: int = 1
    baud_rate: int = 115200
    data_bits: int = 8

class DeviceRegistry:
    """Registry of supported device configurations"""
    
    # XY6020L Register Map (based on typical XY series layout)
    XY6020L_REGISTERS = RegisterMap(
        voltage_set=0x00,
        current_set=0x01,
        voltage_read=0x02,
        current_read=0x03,
        power_read=0x04,
        voltage_in=0x05,
        output_enable=0x0A,
        lock=0x0F,
        protection_status=0x10,
        cv_cc_mode=0x11,
        model_id=0x0B,
        firmware_version=0x0C,
        ovp_threshold=0x06,  # Over-voltage protection
        ocp_threshold=0x07,  # Over-current protection
        opp_threshold=0x08,  # Over-power protection
        temperature=0x09     # Internal temperature
    )
    
    XY6015L_REGISTERS = RegisterMap(
        voltage_set=0x00,
        current_set=0x01,
        voltage_read=0x02,
        current_read=0x03,
        power_read=0x04,
        voltage_in=0x05,
        output_enable=0x0A,
        lock=0x0F,
        protection_status=0x10,
        cv_cc_mode=0x11,
        model_id=0x0B,
        firmware_version=0x0C
    )
    
    DEVICE_SPECS = {
        DeviceModel.XY6020L: DeviceSpecs(
            max_voltage=60.0,
            max_current=20.0,
            max_power=1200.0,
            voltage_resolution=2,
            current_resolution=3,
            power_resolution=1
        ),
        DeviceModel.XY6015L: DeviceSpecs(
            max_voltage=60.0,
            max_current=15.0,
            max_power=900.0,
            voltage_resolution=2,
            current_resolution=3,
            power_resolution=1
        ),
        DeviceModel.DPS5005: DeviceSpecs(
            max_voltage=50.0,
            max_current=5.0,
            max_power=250.0,
            voltage_resolution=2,
            current_resolution=3,
            power_resolution=1
        )
    }
    
    REGISTER_MAPS = {
        DeviceModel.XY6020L: XY6020L_REGISTERS,
        DeviceModel.XY6015L: XY6015L_REGISTERS,
        DeviceModel.DPS5005: XY6015L_REGISTERS  # Similar to XY6015L
    }
    
    @classmethod
    def get_device_specs(cls, model: DeviceModel) -> DeviceSpecs:
        """Get device specifications for a model"""
        return cls.DEVICE_SPECS.get(model)
    
    @classmethod
    def get_register_map(cls, model: DeviceModel) -> RegisterMap:
        """Get register map for a model"""
        return cls.REGISTER_MAPS.get(model)
    
    @classmethod
    def detect_device_model(cls, model_id: int) -> DeviceModel:
        """Detect device model from Modbus model ID"""
        model_mapping = {
            0x6020: DeviceModel.XY6020L,
            0x6015: DeviceModel.XY6015L,
            0x5005: DeviceModel.DPS5005,
            0x3005: DeviceModel.DPS3005
        }
        return model_mapping.get(model_id, DeviceModel.XY6015L)  # Default fallback
