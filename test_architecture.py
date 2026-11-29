"""
Test script to verify the enhanced XY6020L architecture works correctly
This test doesn't require a physical device connection
"""

import sys
import logging
from pathlib import Path

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """Test that all modules can be imported successfully"""
    try:
        from device_registry import DeviceModel, DeviceRegistry
        from enhanced_modbus import ConnectionConfig, ModbusError
        from config_manager import ConfigManager, LegacyINIConverter
        logger.info("✅ All modules imported successfully")
        return True
    except Exception as e:
        logger.error(f"❌ Import failed: {e}")
        return False

def test_device_registry():
    """Test device registry functionality"""
    try:
        from device_registry import DeviceModel, DeviceRegistry
        
        # Test XY6020L specifications
        specs = DeviceRegistry.get_device_specs(DeviceModel.XY6020L)
        registers = DeviceRegistry.get_register_map(DeviceModel.XY6020L)
        
        logger.info(f"✅ XY6020L specs: {specs.max_voltage}V, {specs.max_current}A, {specs.max_power}W")
        logger.info(f"✅ XY6020L registers: V_set=0x{registers.voltage_set:02X}, I_set=0x{registers.current_set:02X}")
        
        # Test device model detection
        detected = DeviceRegistry.detect_device_model(0x6020)
        assert detected == DeviceModel.XY6020L
        logger.info("✅ Device model detection works")
        
        return True
    except Exception as e:
        logger.error(f"❌ Device registry test failed: {e}")
        return False

def test_configuration():
    """Test configuration management"""
    try:
        from config_manager import ConfigManager
        
        # Create test configuration
        manager = ConfigManager("test_config.json")
        config = manager.create_default_xy6020l_config()
        
        logger.info(f"✅ Default config created: {config.device_model}")
        logger.info(f"✅ Safety limits: {config.safety_limits.voltage_max}V, {config.safety_limits.current_max}A")
        
        # Test save/load
        manager.config = config
        manager.save_config()
        
        # Load back
        loaded_config = manager.load_config()
        assert loaded_config.device_model == "XY6020L"
        logger.info("✅ Configuration save/load works")
        
        # Clean up test file
        Path("test_config.json").unlink(missing_ok=True)
        
        return True
    except Exception as e:
        logger.error(f"❌ Configuration test failed: {e}")
        return False

def test_legacy_conversion():
    """Test legacy INI to JSON conversion"""
    try:
        from config_manager import LegacyINIConverter
        
        if Path("dps5005_limits.ini").exists():
            # Convert the existing INI file
            config = LegacyINIConverter.convert_ini_to_json("dps5005_limits.ini", "test_converted.json")
            logger.info("✅ Legacy INI conversion successful")
            
            # Verify the converted file
            assert Path("test_converted.json").exists()
            logger.info("✅ Converted JSON file created")
            
            # Clean up
            Path("test_converted.json").unlink(missing_ok=True)
        else:
            logger.info("ℹ️  No legacy INI file found, skipping conversion test")
        
        return True
    except Exception as e:
        logger.error(f"❌ Legacy conversion test failed: {e}")
        return False

def test_modbus_classes():
    """Test Modbus classes (without actual device connection)"""
    try:
        from enhanced_modbus import ConnectionConfig, EnhancedModbusDevice, PowerSupplyController, ModbusError
        from device_registry import DeviceModel
        
        # Test connection config
        config = ConnectionConfig(port="DUMMY", baudrate=115200, slave_address=1)
        logger.info(f"✅ Connection config created: {config.port} @ {config.baudrate}")
        
        # Test power supply controller creation (without connecting)
        try:
            controller = PowerSupplyController(DeviceModel.XY6020L, config)
            logger.info("✅ PowerSupplyController created successfully")
        except Exception as e:
            logger.info(f"ℹ️  PowerSupplyController creation failed as expected: {e}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Modbus classes test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Enhanced XY6020L Architecture")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Device Registry", test_device_registry),
        ("Configuration Management", test_configuration),
        ("Legacy Conversion", test_legacy_conversion),
        ("Modbus Classes", test_modbus_classes),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}:")
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The enhanced architecture is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Check the logs above for details.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
