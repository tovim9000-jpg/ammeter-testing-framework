import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from src.testing.test_framework import AmmeterTestFramework
import threading
import time
from src.ammeters.main import (
    run_greenlee_emulator,
    run_entes_emulator,
    run_circutor_emulator
)

class TestAmmeterFramework(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """
        Start the ammeters before running tests
        """
        cls.threads = [
            threading.Thread(target=run_greenlee_emulator, daemon=True),
            threading.Thread(target=run_entes_emulator, daemon=True),
            threading.Thread(target=run_circutor_emulator, daemon=True)
        ]
        
        for thread in cls.threads:
            thread.start()
            
        time.sleep(5)  # Wait for servers to start
        
    def setUp(self):
        """
        Preparation before each test
        """
        self.framework = AmmeterTestFramework()

    def test_greenlee_measurements(self):
        """
        Test measurements from Greenlee ammeter
        """
        results = self.framework.run_test("greenlee")
        self.assertIn("metadata", results)
        self.assertIn("measurements", results)
        self.assertIn("analysis", results)
        
        # Verify measurement range
        for measurement in results["measurements"]:
            self.assertGreater(measurement["value"], 0)
            self.assertLess(measurement["value"], 100)

    def test_entes_measurements(self):
        """
        Test measurements from ENTES ammeter
        """
        results = self.framework.run_test("entes")
        self.assertIn("analysis", results)
        
        # Verify statistical analysis
        analysis = results["analysis"]
        self.assertIn("mean", analysis)
        self.assertIn("std_dev", analysis)
        self.assertIn("outliers_count", analysis)

    def test_circutor_measurements(self):
        """
        Test measurements from CIRCUTOR ammeter
        """
        results = self.framework.run_test("circutor")
        
        # Verify metadata
        metadata = results["metadata"]
        self.assertEqual(metadata["ammeter_type"], "circutor")
        self.assertIn("test_id", metadata)
        self.assertIn("timestamp", metadata)

    def test_invalid_ammeter_type(self):
        """
        Test handling of invalid ammeter type
        """
        with self.assertRaises(ValueError):
            self.framework.run_test("invalid_type")

if __name__ == '__main__':
    unittest.main() 