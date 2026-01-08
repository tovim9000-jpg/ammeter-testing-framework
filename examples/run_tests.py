from src.testing.test_framework import AmmeterTestFramework

def main():
    # Create test framework instance
    framework = AmmeterTestFramework()
    
    # Run tests for all ammeter types
    ammeter_types = ["greenlee", "entes", "circutor"]
    results = {}
    
    for ammeter_type in ammeter_types:
        print(f"Testing {ammeter_type} ammeter...")
        results[ammeter_type] = framework.run_test(ammeter_type)
        
    # Compare results
    for ammeter_type, result in results.items():
        print(f"\nResults for {ammeter_type}:")
        print(f"Mean current: {result['analysis']['mean']:.3f} A")
        print(f"Standard deviation: {result['analysis']['std_dev']:.3f} A")

if __name__ == "__main__":
    main() 