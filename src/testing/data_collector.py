import time
from typing import List, Dict, Optional
from .unified_api import UnifiedAmmeterAPI


class DataCollector:
    """Collects measurements from ammeters with configurable sampling"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.api = UnifiedAmmeterAPI(config)
        self.error_count = 0
        self.max_errors = config.get("max_errors", 10)
        
    def collect_measurements(self, ammeter_type: str, test_id: str) -> List[Dict]:
        """
        Collect measurements from the specified ammeter
        
        Args:
            ammeter_type: Type of ammeter ('greenlee', 'entes', or 'circutor')
            test_id: Unique test identifier
            
        Returns:
            List of measurement dictionaries with timestamp, value, and test_id
        """
        if ammeter_type not in self.config["ammeters"]:
            raise ValueError(f"Unknown ammeter type: {ammeter_type}")
        
        measurements = []
        sampling_config = self.config["testing"]["sampling"]
        
        # Calculate sampling interval
        sampling_frequency = sampling_config.get("sampling_frequency_hz", 1.0)
        interval = 1.0 / sampling_frequency if sampling_frequency > 0 else 0.0
        
        # Determine number of measurements
        total_duration = sampling_config.get("total_duration_seconds", 60)
        measurements_count = sampling_config.get("measurements_count", None)
        
        if measurements_count is None:
            # Calculate from duration and frequency
            measurements_count = int(total_duration * sampling_frequency)
        
        # Collect measurements with precise timing
        start_time = time.time()
        test_start_time = start_time
        
        for i in range(measurements_count):
            measurement_start = time.time()
            
            try:
                # Get measurement from ammeter
                value = self.api.get_measurement(ammeter_type)
                
                if value is not None:
                    measurements.append({
                        "timestamp": measurement_start,
                        "value": value,
                        "test_id": test_id,
                        "measurement_index": i
                    })
                else:
                    self.error_count += 1
                    if self.error_count >= self.max_errors:
                        raise RuntimeError(
                            f"Too many measurement errors ({self.error_count})"
                        )
                        
            except Exception as e:
                self.error_count += 1
                print(f"Warning: Measurement {i} failed: {str(e)}")
                if self.error_count >= self.max_errors:
                    raise RuntimeError(
                        f"Too many measurement errors ({self.error_count}): {str(e)}"
                    )
            
            # Maintain precise timing
            elapsed = time.time() - measurement_start
            if elapsed < interval:
                time.sleep(interval - elapsed)
            
            # Check if we've exceeded total duration
            if time.time() - test_start_time >= total_duration:
                break
        
        if not measurements:
            raise RuntimeError(
                f"No valid measurements collected from {ammeter_type}"
            )
        
        return measurements
