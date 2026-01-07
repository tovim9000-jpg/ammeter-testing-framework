#!/usr/bin/env python3
"""
Main Test Runner for Ammeter Testing Framework
This script starts the ammeter emulators and runs comprehensive tests
"""
import sys
import os
import threading
import time
import argparse

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import (
    run_greenlee_emulator,
    run_entes_emulator,
    run_circutor_emulator
)
from src.testing.test_framework import AmmeterTestFramework


def start_ammeter_emulators():
    """Start all ammeter emulators in separate threads"""
    print("Starting ammeter emulators...")
    
    threads = [
        threading.Thread(target=run_greenlee_emulator, daemon=True),
        threading.Thread(target=run_entes_emulator, daemon=True),
        threading.Thread(target=run_circutor_emulator, daemon=True)
    ]
    
    for thread in threads:
        thread.start()
    
    # Wait for servers to initialize
    print("Waiting for emulators to initialize...")
    time.sleep(3)
    print("Emulators started successfully!\n")


def run_single_test(ammeter_type: str, config_path: str = "config/test_config.yaml"):
    """Run test for a single ammeter type"""
    framework = AmmeterTestFramework(config_path)
    results = framework.run_test(ammeter_type)
    
    # Print summary
    print("\n" + "="*60)
    print(f"Test Results Summary for {ammeter_type.upper()}")
    print("="*60)
    print(f"Test ID: {results['metadata']['test_id']}")
    print(f"Measurements Collected: {results['metadata']['measurements_count']}")
    print(f"\nStatistical Analysis:")
    analysis = results['analysis']
    print(f"  Mean Current: {analysis.get('mean', 'N/A'):.6f} A")
    print(f"  Median Current: {analysis.get('median', 'N/A'):.6f} A")
    print(f"  Standard Deviation: {analysis.get('std_dev', 'N/A'):.6f} A")
    print(f"  Min Current: {analysis.get('min', 'N/A'):.6f} A")
    print(f"  Max Current: {analysis.get('max', 'N/A'):.6f} A")
    if 'outliers_count' in analysis:
        print(f"  Outliers Detected: {analysis['outliers_count']}")
    print("="*60 + "\n")
    
    return results


def run_all_tests(config_path: str = "config/test_config.yaml"):
    """Run tests for all ammeter types"""
    framework = AmmeterTestFramework(config_path)
    all_results = framework.run_all_tests()
    
    # Print summary for all tests
    print("\n" + "="*60)
    print("COMPREHENSIVE TEST RESULTS SUMMARY")
    print("="*60)
    
    for ammeter_type, result in all_results.items():
        if ammeter_type == "accuracy_comparison":
            continue
        
        if "error" in result:
            print(f"\n{ammeter_type.upper()}: FAILED - {result['error']}")
        elif "metadata" in result:
            metadata = result['metadata']
            analysis = result.get('analysis', {})
            print(f"\n{ammeter_type.upper()}:")
            print(f"  Test ID: {metadata['test_id']}")
            print(f"  Status: {metadata.get('status', 'unknown')}")
            print(f"  Measurements: {metadata.get('measurements_count', 0)}")
            print(f"  Mean: {analysis.get('mean', 0):.6f} A")
            print(f"  Std Dev: {analysis.get('std_dev', 0):.6f} A")
    
    # Print accuracy comparison if available
    if "accuracy_comparison" in all_results:
        print("\n" + "="*60)
        print("ACCURACY COMPARISON")
        print("="*60)
        comparison = all_results["accuracy_comparison"]
        
        if "precision_ranking" in comparison:
            print("\nPrecision Ranking (best to worst):")
            for i, ranking in enumerate(comparison["precision_ranking"], 1):
                print(f"  {i}. {ranking['ammeter_type']}: "
                      f"CV={ranking['coefficient_of_variation']:.4f}, "
                      f"Precision Score={ranking['precision_score']:.4f}")
        
        if "consistency_analysis" in comparison:
            print("\nConsistency Analysis:")
            for ammeter_type, consistency in comparison["consistency_analysis"].items():
                print(f"  {ammeter_type}: CV={consistency['coefficient_of_variation']:.4f}, "
                      f"Score={consistency['consistency_score']:.4f}")
    
    print("\n" + "="*60)
    print("All test results saved to results/ directory")
    print("="*60 + "\n")
    
    return all_results


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Ammeter Testing Framework - Run comprehensive tests on ammeter emulators"
    )
    parser.add_argument(
        "--ammeter",
        choices=["greenlee", "entes", "circutor", "all"],
        default="all",
        help="Ammeter type to test (default: all)"
    )
    parser.add_argument(
        "--config",
        default="config/test_config.yaml",
        help="Path to configuration file (default: config/test_config.yaml)"
    )
    parser.add_argument(
        "--no-emulators",
        action="store_true",
        help="Don't start emulators (assume they're already running)"
    )
    
    args = parser.parse_args()
    
    # Start emulators unless told not to
    if not args.no_emulators:
        start_ammeter_emulators()
    else:
        print("Skipping emulator startup (assuming they're already running)")
        time.sleep(1)
    
    try:
        if args.ammeter == "all":
            run_all_tests(args.config)
        else:
            run_single_test(args.ammeter, args.config)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError running tests: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

