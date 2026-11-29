"""
Secure Configuration Management for XY6020L Power Supply GUI
Replaces the dangerous exec() approach with safe JSON/TOML configuration
"""

import json
from typing import Dict, Any, Optional

try:
    import toml
    TOML_AVAILABLE = True
except ImportError:
    TOML_AVAILABLE = False
from dataclasses import dataclass, asdict
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

@dataclass
class SafetyLimits:
    """Safety limits for power supply operation"""
    voltage_max: float
    current_max: float
    power_max: float
    voltage_min: float = 0.0
    current_min: float = 0.0
    
@dataclass 
class PlotSettings:
    """Plot appearance and behavior settings"""
    x_axis_color: str = "#ffffff"
    y1_axis_color: str = "#ff0000"  # Voltage - Red
    y2_axis_color: str = "#0000ff"  # Current - Blue
    x_pen_weight: int = 1
    y1_pen_weight: int = 2
    y2_pen_weight: int = 2
    update_interval_ms: int = 1000
    max_plot_points: int = 1000

@dataclass
class ConnectionSettings:
    """Serial/Modbus connection settings"""
    port: str = ""  # Empty for auto-scan
    baudrate: int = 115200
    slave_address: int = 1
    timeout: float = 0.5
    auto_connect: bool = True

@dataclass
class DisplaySettings:
    """Display precision and formatting"""
    voltage_decimals: int = 2
    current_decimals: int = 3
    power_decimals: int = 1
    temperature_decimals: int = 1

@dataclass
class ApplicationConfig:
    """Complete application configuration"""
    safety_limits: SafetyLimits
    connection: ConnectionSettings
    display: DisplaySettings
    plot: PlotSettings
    device_model: str = "XY6020L"
    
    # CSV automation settings
    csv_enabled: bool = True
    csv_auto_save: bool = False
    csv_save_interval: int = 60  # seconds

class ConfigManager:
    """Secure configuration manager with validation"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.config: Optional[ApplicationConfig] = None
        
    def create_default_xy6020l_config(self) -> ApplicationConfig:
        """Create default configuration for XY6020L"""
        return ApplicationConfig(
            safety_limits=SafetyLimits(
                voltage_max=60.0,
                current_max=20.0,
                power_max=1200.0
            ),
            connection=ConnectionSettings(),
            display=DisplaySettings(),
            plot=PlotSettings(),
            device_model="XY6020L"        )
    
    def create_default_xy6015l_config(self) -> ApplicationConfig:
        """Create default configuration for XY6015L"""
        return ApplicationConfig(
            safety_limits=SafetyLimits(
                voltage_max=60.0,
                current_max=15.0,
                power_max=900.0
            ),
            connection=ConnectionSettings(),
            display=DisplaySettings(),
            plot=PlotSettings(),
            device_model="XY6015L"
        )
    
    def load_config(self) -> ApplicationConfig:
        """Load configuration from file with fallback to defaults"""
        if not self.config_file.exists():
            logger.info(f"Config file {self.config_file} not found, creating default XY6020L config")
            self.config = self.create_default_xy6020l_config()
            self.save_config()
            return self.config
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                if self.config_file.suffix.lower() == '.json':
                    data = json.load(f)
                elif self.config_file.suffix.lower() == '.toml' and TOML_AVAILABLE:
                    data = toml.load(f)
                else:
                    data = json.load(f)  # Default to JSON
            
            # Convert dict to dataclass
            self.config = self._dict_to_config(data)
            logger.info(f"Loaded configuration from {self.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to load config: {e}, using defaults")
            self.config = self.create_default_xy6020l_config()
            
        return self.config
    
    def save_config(self):
        """Save current configuration to file"""
        if not self.config:
            logger.warning("No configuration to save")
            return
            
        try:
            # Convert dataclass to dict
            data = asdict(self.config)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                if self.config_file.suffix.lower() == '.json':
                    json.dump(data, f, indent=2, ensure_ascii=False)
                elif self.config_file.suffix.lower() == '.toml':
                    toml.dump(data, f)
                else:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved configuration to {self.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
    
    def _dict_to_config(self, data: Dict[str, Any]) -> ApplicationConfig:
        """Convert dictionary to ApplicationConfig with validation"""
        try:
            # Extract nested dictionaries
            safety_limits = SafetyLimits(**data.get('safety_limits', {}))
            connection = ConnectionSettings(**data.get('connection', {}))
            display = DisplaySettings(**data.get('display', {}))
            plot = PlotSettings(**data.get('plot', {}))
              # Create main config
            config = ApplicationConfig(
                safety_limits=safety_limits,
                connection=connection,
                display=display,
                plot=plot,
                device_model=data.get('device_model', 'XY6020L'),
                csv_enabled=data.get('csv_enabled', True),
                csv_auto_save=data.get('csv_auto_save', False),
                csv_save_interval=data.get('csv_save_interval', 60)
            )
            
            # Validate configuration
            self._validate_config(config)
            return config
            
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            raise ValueError(f"Invalid configuration: {e}")
    
    def _validate_config(self, config: ApplicationConfig):
        """Validate configuration values"""
        # Validate safety limits
        if config.safety_limits.voltage_max <= 0:
            raise ValueError("Maximum voltage must be positive")
        if config.safety_limits.current_max <= 0:
            raise ValueError("Maximum current must be positive")
        if config.safety_limits.power_max <= 0:
            raise ValueError("Maximum power must be positive")
            
        # Validate connection settings
        if config.connection.baudrate not in [9600, 19200, 38400, 57600, 115200]:
            logger.warning(f"Unusual baudrate: {config.connection.baudrate}")
            
        if config.connection.slave_address < 1 or config.connection.slave_address > 247:
            raise ValueError("Slave address must be 1-247")
            
        # Validate display settings
        if config.display.voltage_decimals < 0 or config.display.voltage_decimals > 6:
            raise ValueError("Voltage decimals must be 0-6")
            
        # Validate plot settings
        if config.plot.update_interval_ms < 100:
            raise ValueError("Plot update interval too fast (min 100ms)")
    
    def update_safety_limits(self, voltage_max: float, current_max: float, power_max: float):
        """Update safety limits and save"""
        if not self.config:
            self.config = self.create_default_xy6020l_config()
            
        self.config.safety_limits.voltage_max = voltage_max
        self.config.safety_limits.current_max = current_max  
        self.config.safety_limits.power_max = power_max
        self.save_config()
    
    def update_connection_settings(self, port: str = "", baudrate: int = 115200, slave_address: int = 1):
        """Update connection settings and save"""
        if not self.config:
            self.config = self.create_default_xy6020l_config()
            
        self.config.connection.port = port
        self.config.connection.baudrate = baudrate
        self.config.connection.slave_address = slave_address
        self.save_config()

# Legacy INI file converter for backward compatibility
class LegacyINIConverter:
    """Convert old INI format to new JSON format"""
    
    @staticmethod
    def convert_ini_to_json(ini_file: str, json_file: str = "config.json"):
        """Convert legacy INI file to new JSON configuration"""
        try:
            import configparser
            
            config_parser = configparser.ConfigParser()
            config_parser.read(ini_file)
            
            # Extract values from INI
            safety_limits = SafetyLimits(
                voltage_max=float(config_parser.get('SectionOne', 'voltage_set_max', fallback=60.0)),
                current_max=float(config_parser.get('SectionOne', 'current_set_max', fallback=20.0)),
                power_max=1200.0  # Not in old INI, calculate or default
            )
            
            display = DisplaySettings(
                voltage_decimals=int(config_parser.get('SectionTwo', 'decimals_vset', fallback=2)),
                current_decimals=int(config_parser.get('SectionTwo', 'decimals_iset', fallback=3)),
                power_decimals=int(config_parser.get('SectionTwo', 'decimals_power', fallback=1))
            )
            
            connection = ConnectionSettings(
                port=config_parser.get('SectionOne', 'port_set', fallback="").strip('"')
            )
            
            # Extract plot colors if available
            plot = PlotSettings()
            if config_parser.has_section('SectionThree'):
                plot.x_axis_color = config_parser.get('SectionThree', 'x_colour', fallback="#ffffff")
                plot.y1_axis_color = config_parser.get('SectionThree', 'y1_colour', fallback="#ff0000") 
                plot.y2_axis_color = config_parser.get('SectionThree', 'y2_colour', fallback="#0000ff")
              # Create new config
            new_config = ApplicationConfig(
                safety_limits=safety_limits,
                connection=connection,
                display=display,
                plot=plot,
                device_model="XY6020L"  # Assume XY6020L for conversion
            )
            
            # Save as JSON
            manager = ConfigManager(json_file)
            manager.config = new_config
            manager.save_config()
            
            logger.info(f"Converted {ini_file} to {json_file}")
            return new_config
            
        except Exception as e:
            logger.error(f"INI conversion failed: {e}")
            raise ValueError(f"Could not convert INI file: {e}")

# Usage example
if __name__ == "__main__":
    # Create or load configuration
    manager = ConfigManager("xy6020l_config.json")
    config = manager.load_config()
    
    print(f"Device: {config.device_model}")
    print(f"Max Voltage: {config.safety_limits.voltage_max}V")
    print(f"Max Current: {config.safety_limits.current_max}A")
    print(f"Connection Port: {config.connection.port or 'Auto-detect'}")
    
    # Convert legacy INI if needed
    # LegacyINIConverter.convert_ini_to_json("dps5005_limits.ini", "xy6020l_config.json")
