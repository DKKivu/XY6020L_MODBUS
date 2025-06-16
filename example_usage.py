"""
Example usage of the enhanced XY6020L Power Supply Controller
Demonstrates the improved architecture with proper error handling and logging
"""

import sys
import logging
from pathlib import Path

# Import the new enhanced modules
from device_registry import DeviceModel
from enhanced_modbus import PowerSupplyController, ConnectionConfig, ModbusError
from config_manager import ConfigManager, LegacyINIConverter

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def auto_detect_device(ports_to_try=None):
    """Auto-detect connected power supply device"""
    if ports_to_try is None:
        import serial.tools.list_ports
        ports_to_try = [port.device for port in serial.tools.list_ports.comports()]
    
    for port in ports_to_try:
        try:
            logger.info(f"Trying port: {port}")
            
            # Try XY6020L first
            config = ConnectionConfig(port=port)
            controller = PowerSupplyController(DeviceModel.XY6020L, config)
            
            if controller.connect():
                # Try to read model ID to verify device
                try:
                    model_id = controller.read_model_id()
                    logger.info(f"Found device with model ID: 0x{model_id:04X}")
                    return controller, port
                except Exception as e:
                    logger.warning(f"Could not read model ID: {e}")
                    return controller, port  # Return anyway if basic connection works
            
        except Exception as e:
            logger.debug(f"Port {port} failed: {e}")
            continue
    
    return None, None

def safe_operation_example():
    """Example of safe power supply operation with proper error handling"""
    
    # Load configuration
    config_manager = ConfigManager("xy6020l_config.json")
    
    # Convert legacy INI if it exists and no JSON config found
    if Path("dps5005_limits.ini").exists() and not Path("xy6020l_config.json").exists():
        logger.info("Converting legacy INI configuration to JSON")
        LegacyINIConverter.convert_ini_to_json("dps5005_limits.ini", "xy6020l_config.json")
    
    app_config = config_manager.load_config()
    
    # Auto-detect device
    controller, port = auto_detect_device()
    if not controller:
        logger.error("No compatible device found")
        return False
    
    logger.info(f"Connected to device on {port}")
    
    try:
        # Read device information
        try:
            model_id = controller.read_model_id()
            firmware = controller.read_firmware_version()
            logger.info(f"Device Model: 0x{model_id:04X}, Firmware: {firmware}")
        except Exception as e:
            logger.warning(f"Could not read device info: {e}")
        
        # Set safe operating parameters
        max_voltage = min(12.0, app_config.safety_limits.voltage_max)  # Example: 12V max
        max_current = min(2.0, app_config.safety_limits.current_max)   # Example: 2A max
        
        logger.info(f"Setting safe limits: {max_voltage}V, {max_current}A")
        
        # Configure power supply
        controller.set_voltage(max_voltage)
        controller.set_current(max_current)
        
        # Read back settings to verify
        v_set = controller.get_voltage_setpoint()
        i_set = controller.get_current_setpoint()
        logger.info(f"Verified settings: {v_set}V, {i_set}A")
        
        # Enable output
        controller.set_output_enable(True)
        logger.info("Output enabled")
        
        # Monitor for a few seconds
        import time
        for i in range(5):
            data = controller.read_all_parameters()
            logger.info(
                f"Monitoring: {data['voltage_actual']:.2f}V, "
                f"{data['current_actual']:.3f}A, "
                f"{data['power']:.1f}W, "
                f"Mode: {data['cv_cc_mode']}"
            )
            
            # Check temperature if available
            if 'temperature' in data:
                logger.info(f"Temperature: {data['temperature']:.1f}°C")
            
            time.sleep(1)
        
        # Safe shutdown
        controller.set_output_enable(False)
        logger.info("Output disabled - safe shutdown")
        
        return True
        
    except ModbusError as e:
        logger.error(f"Modbus communication error: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return False
    finally:
        # Always ensure safe disconnect
        controller.disconnect()
        logger.info("Disconnected from device")

def csv_automation_example():
    """Example of CSV-based automation with the new architecture"""
    
    # Sample CSV automation data
    csv_data = [
        {"time": 0,   "voltage": 0.0,  "current": 0.5},  # Start at 0V
        {"time": 2,   "voltage": 5.0,  "current": 0.5},  # Ramp to 5V
        {"time": 5,   "voltage": 5.0,  "current": 1.0},  # Increase current
        {"time": 10,  "voltage": 12.0, "current": 1.0},  # Increase voltage
        {"time": 15,  "voltage": 12.0, "current": 0.1},  # Reduce current
        {"time": 18,  "voltage": 0.0,  "current": 0.1},  # Ramp down
    ]
    
    controller, port = auto_detect_device()
    if not controller:
        logger.error("No device found for CSV automation")
        return False
    
    try:
        logger.info("Starting CSV automation sequence")
        
        # Ensure output is enabled
        controller.set_output_enable(True)
        
        import time
        start_time = time.time()
        
        for step in csv_data:
            # Wait for the specified time
            elapsed = time.time() - start_time
            wait_time = step["time"] - elapsed
            if wait_time > 0:
                logger.info(f"Waiting {wait_time:.1f}s until next step")
                time.sleep(wait_time)
            
            # Apply settings
            controller.set_voltage(step["voltage"])
            controller.set_current(step["current"])
            
            logger.info(f"Step: {step['voltage']}V, {step['current']}A")
            
            # Read back actual values
            data = controller.read_all_parameters()
            logger.info(
                f"Actual: {data['voltage_actual']:.2f}V, "
                f"{data['current_actual']:.3f}A, "
                f"{data['power']:.1f}W"
            )
        
        # Safe shutdown
        controller.set_output_enable(False)
        logger.info("CSV automation completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"CSV automation failed: {e}")
        controller.set_output_enable(False)  # Emergency shutdown
        return False
    finally:
        controller.disconnect()

if __name__ == "__main__":
    print("XY6020L Power Supply Enhanced Controller Examples")
    print("=" * 50)
    
    print("\n1. Safe Operation Example:")
    if safe_operation_example():
        print("✓ Safe operation completed successfully")
    else:
        print("✗ Safe operation failed")
    
    print("\n2. CSV Automation Example:")
    if csv_automation_example():
        print("✓ CSV automation completed successfully")
    else:
        print("✗ CSV automation failed")
    
    print("\nExamples completed. Check the logs for detailed information.")
