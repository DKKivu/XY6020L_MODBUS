# XY6020L Enhanced Power Supply GUI

A comprehensive Python GUI application for controlling XY6020L (and compatible XY-series) DC power supplies via Modbus RTU protocol.

## 🚀 Features

### Original Features
- Real-time voltage, current, and power monitoring
- Interactive plotting with dual Y-axis (voltage/current)
- CSV-based automation sequences
- Safety limits and protection
- Intuitive dial controls and numeric inputs

### ✨ Enhanced Architecture (New!)
- **Modular Design**: Clean separation of concerns
- **Multi-Device Support**: XY6020L, XY6015L, DPS5005 compatibility
- **Enhanced Security**: Removed dangerous `exec()` usage
- **Robust Error Handling**: Comprehensive exception handling and recovery
- **Type Safety**: Full type hints and validation
- **Modern Configuration**: JSON-based config with legacy INI conversion

## 📋 Requirements

- Python 3.8+
- PyQt5
- pyqtgraph
- pyserial
- minimalmodbus
- numpy

## 🔧 Installation

1. Clone this repository:
```bash
git clone https://github.com/DKKivu/XY6020L_MODBUS.git
cd XY6020L_MODBUS
```

2. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## 🎯 Quick Start

### Original GUI
```bash
python dps_GUI_program.py
```

### Enhanced Architecture Examples
```bash
# Test the enhanced architecture
python test_architecture.py

# Run example usage scenarios
python example_usage.py
```

## 🏗️ Architecture Overview

### Core Modules
- **`device_registry.py`**: Device specifications and register mappings
- **`enhanced_modbus.py`**: Robust Modbus communication with error handling
- **`config_manager.py`**: Secure configuration management
- **`dps_GUI_program.py`**: Main GUI application
- **`dps_modbus.py`**: Legacy Modbus interface (enhanced for security)

### Configuration
- **Legacy**: `dps5005_limits.ini` (automatically converted)
- **Modern**: `xy6020l_config.json` (secure, validated)

## 🔌 Device Compatibility

| Device | Max Voltage | Max Current | Max Power | Status |
|--------|-------------|-------------|-----------|--------|
| XY6020L | 60V | 20A | 1200W | ✅ Native Support |
| XY6015L | 60V | 15A | 900W | ✅ Supported |
| DPS5005 | 50V | 5A | 250W | ✅ Supported |

## 📖 Usage Examples

### Basic Device Control
```python
from enhanced_modbus import PowerSupplyController, ConnectionConfig
from device_registry import DeviceModel

# Connect to XY6020L
controller = PowerSupplyController(
    DeviceModel.XY6020L,
    ConnectionConfig(port="COM1")
)

if controller.connect():
    # Set 12V, 2A
    controller.set_voltage(12.0)
    controller.set_current(2.0)
    controller.set_output_enable(True)
    
    # Monitor
    data = controller.read_all_parameters()
    print(f"Output: {data['voltage_actual']}V, {data['current_actual']}A")
    
    # Safe shutdown
    controller.set_output_enable(False)
    controller.disconnect()
```

### Configuration Management
```python
from config_manager import ConfigManager

# Load configuration
manager = ConfigManager("xy6020l_config.json")
config = manager.load_config()

# Access settings
print(f"Max Voltage: {config.safety_limits.voltage_max}V")
print(f"Max Current: {config.safety_limits.current_max}A")
```

## 🛡️ Security Improvements

### Before (Dangerous)
```python
# ❌ SECURITY RISK - Could execute arbitrary code
exec("self.%s = %s" % (option, value))
```

### After (Safe)
```python
# ✅ SECURE - Safe type conversion with validation
try:
    if '.' in value or 'e' in value.lower():
        setattr(self, option, float(value.strip('"')))
    # ... proper validation
```

## 🧪 Testing

Run the comprehensive test suite:
```bash
python test_architecture.py
```

Expected output:
```
🧪 Testing Enhanced XY6020L Architecture
==================================================
✅ Module Imports PASSED
✅ Device Registry PASSED  
✅ Configuration Management PASSED
✅ Legacy Conversion PASSED
✅ Modbus Classes PASSED

📊 Test Results: 5/5 tests passed
🎉 All tests passed!
```

## 📁 Project Structure

```
XY6020L_MODBUS/
├── dps_GUI_program.py          # Main GUI application
├── dps_modbus.py               # Legacy Modbus interface (enhanced)
├── device_registry.py          # Device specifications
├── enhanced_modbus.py          # Modern Modbus communication
├── config_manager.py           # Configuration management
├── example_usage.py            # Usage examples
├── test_architecture.py        # Test suite
├── dps_GUI.ui                  # GUI layout
├── dps5005_limits.ini          # Legacy configuration
├── xy6020l_config.json         # Modern configuration
├── requirements.txt            # Dependencies
├── requirements_enhanced.txt   # Enhanced dependencies
└── icon/                       # GUI icons
    ├── led_on.png
    └── led_off.png
```

## 🔄 Migration Guide

### From Original to Enhanced Architecture

1. **Automatic Configuration Migration**:
   ```python
   from config_manager import LegacyINIConverter
   LegacyINIConverter.convert_ini_to_json("dps5005_limits.ini", "xy6020l_config.json")
   ```

2. **Replace Modbus Code**:
   ```python
   # Old way
   from dps_modbus import Serial_modbus, Dps5005
   
   # New way
   from enhanced_modbus import PowerSupplyController
   from device_registry import DeviceModel
   ```

3. **Enhanced Error Handling**:
   ```python
   try:
       controller.set_voltage(12.0)
   except ModbusError as e:
       logger.error(f"Communication failed: {e}")
       # Automatic retry or fallback
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Original DPS3005 MODBUS Example by Luke (www.ls-homeprojects.co.uk)
- XY6015L_pyGUI project contributors
- MinimalModbus library developers
- PyQt5 and pyqtgraph communities

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/DKKivu/XY6020L_MODBUS/issues)
- **Discussions**: [GitHub Discussions](https://github.com/DKKivu/XY6020L_MODBUS/discussions)

## 🔗 Related Projects

- [MinimalModbus](https://github.com/pyhys/minimalmodbus)
- [PyQtGraph](https://github.com/pyqtgraph/pyqtgraph)
- [DPS Power Supply Tools](https://github.com/Ralim/DPSxxxx)
