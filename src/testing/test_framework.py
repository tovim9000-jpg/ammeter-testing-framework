import time
import uuid
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

from src.utils.config import load_config, validate_config
from src.testing.data_collector import DataCollector
from src.testing.result_analyzer import ResultAnalyzer
from src.testing.visualizer import DataVisualizer
from src.testing.accuracy_assessor import AccuracyAssessor


class AmmeterTestFramework:
    """Comprehensive testing framework for ammeter measurement systems"""
    
    def __init__(self, config_path: str = "config/test_config.yaml"):
        """
        Initialize the test framework
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config = load_config(config_path)
        validate_config(self.config)
        
        self.data_collector = DataCollector(self.config)
        self.result_analyzer = ResultAnalyzer(self.config)
        self.visualizer = DataVisualizer(self.config)
        self.accuracy_assessor = AccuracyAssessor(self.config)
        self.test_id = str(uuid.uuid4())
        
    def run_test(self, ammeter_type: str) -> Dict:
        """
        Run a complete test on a specific ammeter
        
        Args:
            ammeter_type: Type of ammeter ('greenlee', 'entes', or 'circutor')
            
        Returns:
            Dictionary containing test results with metadata, measurements, and analysis
        """
        if ammeter_type not in self.config["ammeters"]:
            raise ValueError(
                f"Unknown ammeter type: {ammeter_type}. "
                f"Available types: {list(self.config['ammeters'].keys())}"
            )
        
        print(f"Starting test for {ammeter_type} ammeter (Test ID: {self.test_id})...")
        
        try:
            # Collect measurements
            print(f"Collecting measurements from {ammeter_type}...")
            measurements = self.data_collector.collect_measurements(
                ammeter_type=ammeter_type,
                test_id=self.test_id
            )
            print(f"Collected {len(measurements)} measurements")
            
            # Analyze results
            print(f"Analyzing results...")
            analysis_results = self.result_analyzer.analyze(measurements)
            
            # Create visualizations if enabled
            if self.config["analysis"]["visualization"]["enabled"]:
                print(f"Creating visualizations...")
                self.visualizer.create_visualizations(
                    measurements,
                    test_id=self.test_id,
                    ammeter_type=ammeter_type
                )
            
            # Prepare metadata
            metadata = {
                "test_id": self.test_id,
                "timestamp": datetime.now().isoformat(),
                "ammeter_type": ammeter_type,
                "test_duration": self.config["testing"]["sampling"]["total_duration_seconds"],
                "sampling_frequency": self.config["testing"]["sampling"]["sampling_frequency_hz"],
                "measurements_count": len(measurements),
                "status": "success"
            }
            
            # Prepare results
            results = {
                "metadata": metadata,
                "measurements": measurements,
                "analysis": analysis_results
            }
            
            # Save results
            self._save_results(results)
            print(f"Test completed successfully. Results saved.")
            
            return results
            
        except Exception as e:
            error_metadata = {
                "test_id": self.test_id,
                "timestamp": datetime.now().isoformat(),
                "ammeter_type": ammeter_type,
                "status": "failed",
                "error": str(e)
            }
            print(f"Test failed: {str(e)}")
            raise RuntimeError(f"Test failed for {ammeter_type}: {str(e)}") from e

    def run_all_tests(self) -> Dict:
        """
        Run tests on all available ammeter types
        
        Returns:
            Dictionary with results for each ammeter type
        """
        all_results = {}
        ammeter_types = list(self.config["ammeters"].keys())
        
        print(f"Running tests for all ammeter types: {ammeter_types}")
        
        for ammeter_type in ammeter_types:
            try:
                # Generate new test ID for each ammeter
                self.test_id = str(uuid.uuid4())
                all_results[ammeter_type] = self.run_test(ammeter_type)
            except Exception as e:
                print(f"Failed to test {ammeter_type}: {str(e)}")
                all_results[ammeter_type] = {"error": str(e)}
        
        # Compare accuracy across ammeters if all tests succeeded
        if all(r.get("metadata", {}).get("status") == "success" 
               for r in all_results.values() if "metadata" in r):
            print("\nComparing accuracy across ammeter types...")
            comparison = self.accuracy_assessor.compare_ammeters(all_results)
            all_results["accuracy_comparison"] = comparison
        
        return all_results

    def _save_results(self, results: Dict) -> None:
        """
        Save test results to file
        
        Args:
            results: Test results dictionary
        """
        save_path = self.config["result_management"]["save_path"]
        os.makedirs(save_path, exist_ok=True)
        
        # Save as JSON
        filename = f"{save_path}/{results['metadata']['test_id']}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=4, ensure_ascii=False)
        
        print(f"Results saved to: {filename}")
