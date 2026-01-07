# Ammeter Testing Framework - Complete Documentation

## Overview

This comprehensive testing framework provides a unified interface for testing multiple ammeter types (Greenlee, ENTES, CIRCUTOR) with advanced statistical analysis, visualization, and accuracy assessment capabilities.

## Features

### ✅ Core Requirements (All Implemented)

1. **Unified Measurement API** ✅
   - Single interface for all ammeter types
   - Consistent error handling and retry logic
   - Connection timeout management

2. **Measurement Sampling** ✅
   - Configurable number of measurements
   - Total test duration control
   - Precise sampling frequency
   - Accurate timing control

3. **Result Analysis** ✅
   - Statistical metrics: mean, median, std dev, min, max
   - Advanced analysis: skewness, kurtosis, confidence intervals
   - Outlier detection
   - Normality testing

4. **Result Management** ✅
   - Unique test run identification (UUID)
   - Comprehensive metadata storage
   - JSON format for easy retrieval
   - Historical result comparison support

5. **Accuracy Assessment** ✅ (Bonus)
   - Cross-ammeter comparison
   - Precision ranking
   - Consistency analysis
   - Correlation analysis

### ✅ Bonus Features (All Implemented)

- **Advanced Visualization** ✅
  - Time series plots
  - Histograms with KDE
  - Box plots
  - Distribution analysis

- **Error Handling** ✅
  - Comprehensive exception handling
  - Retry mechanisms
  - Connection validation
  - Graceful degradation

- **Configuration-Driven Testing** ✅
  - YAML-based configuration
  - Flexible parameter adjustment
  - Validation and error checking

## Project Structure

```
Test_QA/
├── Ammeters/                    # Ammeter emulators
│   ├── __init__.py
│   ├── base_ammeter.py
│   ├── Circutor_Ammeter.py
│   ├── Entes_Ammeter.py
│   ├── Greenlee_Ammeter.py
│   └── client.py
├── src/
│   ├── testing/                 # Testing framework
│   │   ├── __init__.py
│   │   ├── unified_api.py       # Unified measurement API
│   │   ├── data_collector.py     # Measurement collection
│   │   ├── result_analyzer.py    # Statistical analysis
│   │   ├── visualizer.py         # Data visualization
│   │   ├── test_framework.py     # Main framework
│   │   └── accuracy_assessor.py  # Accuracy comparison
│   └── utils/                    # Utilities
│       ├── __init__.py
│       ├── config.py             # Configuration loader
│       └── logger.py             # Logging utilities
├── config/
│   └── test_config.yaml          # Test configuration
├── results/                      # Test results (generated)
│   ├── *.json                    # Test result files
│   └── plots/                    # Visualization plots
├── main.py                       # Ammeter emulator starter
├── run_tests.py                  # Main test runner
└── requirements.txt             # Python dependencies
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Libraries Installed:**
- `numpy>=1.21.0` - Numerical computations
- `scipy>=1.7.0` - Statistical analysis
- `matplotlib>=3.4.0` - Plotting and visualization
- `seaborn>=0.11.0` - Advanced statistical visualization
- `pyyaml>=6.0` - YAML configuration parsing
- `pandas>=1.3.0` - Data manipulation (for future extensions)

### Step 2: Verify Installation

```bash
python -c "import numpy, scipy, matplotlib, seaborn, yaml, pandas; print('All dependencies installed')"
```

## Configuration

The framework uses `config/test_config.yaml` for configuration. Key settings:

```yaml
testing:
  sampling:
    measurements_count: 100      # Number of measurements
    total_duration_seconds: 60    # Total test duration
    sampling_frequency_hz: 10    # Sampling frequency

ammeters:
  greenlee:
    port: 5000
    command: "MEASURE_GREENLEE -get_measurement"
  entes:
    port: 5001
    command: "MEASURE_ENTES -get_data"
  circutor:
    port: 5002
    command: "MEASURE_CIRCUTOR -get_measurement -current"

analysis:
  statistical_metrics:
    - mean
    - median
    - std_dev
    - min
    - max
  visualization:
    enabled: true
    plot_types:
      - time_series
      - histogram
      - box_plot

result_management:
  save_path: "results/"
  save_format: "json"
```

## Usage

### Basic Usage

#### Run All Tests

```bash
python run_tests.py
```

This will:
1. Start all ammeter emulators
2. Run tests on all ammeter types
3. Generate statistical analysis
4. Create visualizations
5. Compare accuracy across ammeters
6. Save all results

#### Run Single Ammeter Test

```bash
python run_tests.py --ammeter greenlee
python run_tests.py --ammeter entes
python run_tests.py --ammeter circutor
```

#### Use Custom Configuration

```bash
python run_tests.py --config path/to/config.yaml
```

#### Skip Emulator Startup (if already running)

```bash
python run_tests.py --no-emulators
```

### Programmatic Usage

```python
from src.testing.test_framework import AmmeterTestFramework

# Initialize framework
framework = AmmeterTestFramework("config/test_config.yaml")

# Run test for single ammeter
results = framework.run_test("greenlee")

# Run tests for all ammeters
all_results = framework.run_all_tests()

# Access results
print(f"Mean current: {results['analysis']['mean']} A")
print(f"Standard deviation: {results['analysis']['std_dev']} A")
```

## Output Structure

### Test Results (JSON)

Each test generates a JSON file in `results/` with:

```json
{
  "metadata": {
    "test_id": "uuid",
    "timestamp": "ISO timestamp",
    "ammeter_type": "greenlee",
    "test_duration": 60,
    "sampling_frequency": 10,
    "measurements_count": 100,
    "status": "success"
  },
  "measurements": [
    {
      "timestamp": 1234567890.123,
      "value": 0.12345,
      "test_id": "uuid",
      "measurement_index": 0
    },
    ...
  ],
  "analysis": {
    "mean": 0.12345,
    "median": 0.12340,
    "std_dev": 0.00123,
    "min": 0.12000,
    "max": 0.12600,
    "skewness": 0.12,
    "kurtosis": -0.45,
    "confidence_interval_95": [0.122, 0.125],
    "is_normal_distribution": true,
    "outliers_count": 2
  }
}
```

### Visualizations

Plots are saved in `results/plots/{test_id}/`:
- `time_series.png` - Measurement over time
- `histogram.png` - Distribution histogram
- `box_plot.png` - Box plot with statistics

### Accuracy Comparison

When running all tests, an accuracy comparison is generated:

```json
{
  "accuracy_comparison": {
    "statistical_comparison": {...},
    "consistency_analysis": {...},
    "precision_ranking": [...],
    "correlation_analysis": {...}
  }
}
```

## Key Components

### 1. Unified Measurement API (`unified_api.py`)

Provides a single interface for all ammeter types:
- Automatic retry logic
- Connection timeout handling
- Error recovery
- Batch measurement support

### 2. Data Collector (`data_collector.py`)

Handles measurement collection:
- Precise timing control
- Configurable sampling
- Error handling and recovery
- Progress tracking

### 3. Result Analyzer (`result_analyzer.py`)

Performs statistical analysis:
- Basic statistics (mean, median, std dev, min, max)
- Advanced metrics (skewness, kurtosis)
- Confidence intervals
- Outlier detection
- Normality testing

### 4. Visualizer (`visualizer.py`)

Creates data visualizations:
- Time series plots
- Histograms with KDE
- Box plots
- Distribution analysis

### 5. Accuracy Assessor (`accuracy_assessor.py`)

Compares ammeter accuracy:
- Statistical comparison
- Consistency analysis
- Precision ranking
- Correlation analysis

## Error Handling

The framework includes comprehensive error handling:

1. **Connection Errors**: Automatic retry with exponential backoff
2. **Measurement Errors**: Graceful degradation with error counting
3. **Configuration Errors**: Validation with clear error messages
4. **Data Errors**: Outlier detection and handling

## Troubleshooting

### Port Already in Use

If you get "Address already in use" errors:

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <pid> /F

# Linux/Mac
lsof -i :5000
kill -9 <pid>
```

### Import Errors

Make sure you're running from the project root:

```bash
cd /path/to/Test_QA
python run_tests.py
```

### Configuration Errors

Validate your configuration:

```python
from src.utils.config import load_config, validate_config
config = load_config("config/test_config.yaml")
validate_config(config)
```

### No Measurements Collected

- Check that ammeter emulators are running
- Verify port numbers in configuration
- Check command formats match ammeter implementations
- Increase connection timeout if needed

## Design Decisions

### 1. Unified API Design

**Decision**: Single API interface for all ammeter types
**Rationale**: Simplifies testing code, enables easy extension to new ammeter types, provides consistent error handling

### 2. Configuration-Driven Testing

**Decision**: YAML-based configuration
**Rationale**: Easy to modify test parameters without code changes, supports different test scenarios, human-readable

### 3. UUID-Based Test IDs

**Decision**: Use UUIDs for test identification
**Rationale**: Guarantees uniqueness, enables easy tracking, supports historical comparison

### 4. JSON Result Format

**Decision**: Store results as JSON
**Rationale**: Human-readable, easy to parse programmatically, supports metadata and nested structures

### 5. Statistical Analysis Approach

**Decision**: Comprehensive statistical metrics
**Rationale**: Provides deep insights into measurement quality, enables accuracy assessment, supports quality assurance requirements

## Extending the Framework

### Adding New Ammeter Types

1. Add ammeter configuration to `config/test_config.yaml`
2. Implement ammeter emulator following `base_ammeter.py` pattern
3. Framework automatically supports it via unified API

### Adding New Analysis Metrics

1. Extend `ResultAnalyzer.analyze()` method
2. Add metric to configuration if needed
3. Update visualization if applicable

### Adding New Visualizations

1. Add plot type to `DataVisualizer`
2. Update configuration `plot_types` list
3. Implement `_create_<plot_type>()` method

## Performance Considerations

- Sampling frequency affects test duration
- Large measurement counts increase processing time
- Visualization generation adds overhead
- Consider disabling visualization for high-frequency tests

## Future Enhancements

Potential improvements:
- Real-time monitoring dashboard
- Database storage for historical results
- Automated test scheduling
- Email/notification on test completion
- Export to Excel/CSV formats
- Machine learning-based anomaly detection

## License

This project is part of an embedded systems quality assurance exercise.

## Contact

For questions or issues, refer to the main project README.

