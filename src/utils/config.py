import yaml
import os
from typing import Dict


def load_config(config_path: str) -> Dict:
    """
    Load configuration from YAML file
    
    Args:
        config_path: Path to configuration YAML file
        
    Returns:
        Configuration dictionary
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        if config is None:
            raise ValueError("Configuration file is empty or invalid")
        
        return config
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML configuration: {str(e)}")
    except Exception as e:
        raise RuntimeError(f"Error loading configuration: {str(e)}")


def validate_config(config: Dict) -> bool:
    """
    Validate configuration structure and values
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    required_sections = ['testing', 'ammeters', 'analysis', 'result_management']
    
    # Check for required sections
    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing required section: {section}")
    
    # Validate testing section
    if 'sampling' not in config['testing']:
        raise ValueError("Missing 'sampling' in 'testing' section")
    
    sampling = config['testing']['sampling']
    if sampling.get('measurements_count', 0) <= 0:
        raise ValueError("measurements_count must be positive")
    if sampling.get('sampling_frequency_hz', 0) <= 0:
        raise ValueError("sampling_frequency_hz must be positive")
    if sampling.get('total_duration_seconds', 0) <= 0:
        raise ValueError("total_duration_seconds must be positive")
    
    # Validate ammeters section
    if not config['ammeters']:
        raise ValueError("No ammeters configured")
    
    for ammeter_type, ammeter_config in config['ammeters'].items():
        if 'port' not in ammeter_config:
            raise ValueError(f"Missing 'port' for ammeter: {ammeter_type}")
        if 'command' not in ammeter_config:
            raise ValueError(f"Missing 'command' for ammeter: {ammeter_type}")
        if not isinstance(ammeter_config['port'], int):
            raise ValueError(f"Port must be an integer for ammeter: {ammeter_type}")
        if ammeter_config['port'] < 1 or ammeter_config['port'] > 65535:
            raise ValueError(f"Port must be between 1 and 65535 for ammeter: {ammeter_type}")
    
    # Validate analysis section
    if 'statistical_metrics' not in config['analysis']:
        raise ValueError("Missing 'statistical_metrics' in 'analysis' section")
    
    # Validate result_management section
    if 'save_path' not in config['result_management']:
        raise ValueError("Missing 'save_path' in 'result_management' section")
    
    return True
