"""
Unified Measurement API for Ammeter Testing Framework
Provides a consistent interface to work with multiple ammeter types
"""
from socket import socket, AF_INET, SOCK_STREAM
from typing import Dict, Optional
import time


class UnifiedAmmeterAPI:
    """Unified API for communicating with different ammeter types"""
    
    def __init__(self, config: Dict):
        """
        Initialize the unified API with configuration
        
        Args:
            config: Configuration dictionary containing ammeter settings
        """
        self.config = config
        self.ammeters = config.get("ammeters", {})
        self.connection_timeout = config.get("connection_timeout", 5.0)
        self.retry_attempts = config.get("retry_attempts", 3)
        self.retry_delay = config.get("retry_delay", 0.5)
    
    def get_measurement(self, ammeter_type: str) -> Optional[float]:
        """
        Get a single current measurement from the specified ammeter
        
        Args:
            ammeter_type: Type of ammeter ('greenlee', 'entes', or 'circutor')
            
        Returns:
            Current measurement in Amperes, or None if measurement failed
        """
        if ammeter_type not in self.ammeters:
            raise ValueError(f"Unknown ammeter type: {ammeter_type}. "
                           f"Available types: {list(self.ammeters.keys())}")
        
        ammeter_config = self.ammeters[ammeter_type]
        port = ammeter_config["port"]
        command = ammeter_config["command"].encode('utf-8')
        
        # Retry logic for robustness
        for attempt in range(self.retry_attempts):
            try:
                return self._request_measurement(port, command)
            except (ConnectionRefusedError, OSError, TimeoutError) as e:
                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    raise ConnectionError(
                        f"Failed to get measurement from {ammeter_type} "
                        f"after {self.retry_attempts} attempts: {str(e)}"
                    )
            except Exception as e:
                raise RuntimeError(
                    f"Unexpected error getting measurement from {ammeter_type}: {str(e)}"
                )
        
        return None
    
    def _request_measurement(self, port: int, command: bytes) -> float:
        """
        Internal method to request a measurement from an ammeter
        
        Args:
            port: Port number of the ammeter
            command: Command bytes to send to the ammeter
            
        Returns:
            Current measurement as float
        """
        with socket(AF_INET, SOCK_STREAM) as s:
            s.settimeout(self.connection_timeout)
            s.connect(('localhost', port))
            s.sendall(command)
            
            data = s.recv(1024)
            if not data:
                raise ConnectionError("No data received from ammeter")
            
            try:
                # Parse the measurement value
                measurement_str = data.decode('utf-8').strip()
                # Remove 'A' suffix if present
                if measurement_str.endswith('A'):
                    measurement_str = measurement_str[:-1].strip()
                
                return float(measurement_str)
            except ValueError as e:
                raise ValueError(
                    f"Failed to parse measurement value: {data.decode('utf-8')}. Error: {str(e)}"
                )
    
    def get_measurements_batch(self, ammeter_type: str, count: int, 
                               interval: float = 0.0) -> list:
        """
        Get multiple measurements from an ammeter
        
        Args:
            ammeter_type: Type of ammeter
            count: Number of measurements to collect
            interval: Time interval between measurements in seconds
            
        Returns:
            List of measurement values
        """
        measurements = []
        for i in range(count):
            measurement = self.get_measurement(ammeter_type)
            if measurement is not None:
                measurements.append(measurement)
            
            # Wait before next measurement (except for the last one)
            if i < count - 1 and interval > 0:
                time.sleep(interval)
        
        return measurements
    
    def test_connection(self, ammeter_type: str) -> bool:
        """
        Test if connection to ammeter is available
        
        Args:
            ammeter_type: Type of ammeter to test
            
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.get_measurement(ammeter_type)
            return True
        except Exception:
            return False
    
    def get_all_ammeter_types(self) -> list:
        """Get list of all available ammeter types"""
        return list(self.ammeters.keys())

