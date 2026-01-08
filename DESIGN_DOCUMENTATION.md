# Design Documentation - Ammeter Testing Framework

## Architecture Overview

The testing framework follows a modular, layered architecture designed for extensibility and maintainability.

```
┌─────────────────────────────────────────────────────────┐
│                  Test Runner (run_tests.py)             │
│              Command-line interface & orchestration     │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│            AmmeterTestFramework (test_framework.py)     │
│         Main framework coordinator                      │
└─────┬──────────┬──────────┬──────────┬──────────────-───┘
      │          │          │          │
      ▼          ▼          ▼          ▼
┌─────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐
│ Unified │ │   Data   │ │  Result  │ │  Accuracy    │
│   API   │ │Collector │ │ Analyzer │ │  Assessor    │
└────┬────┘ └─────┬────┘ └─────┬────┘ └──────┬───────┘
     │            │            │             │
     ▼            ▼            ▼             ▼
┌──────────────────────────────────────────────────────┐
│           Ammeter Emulators (Ammeters/)              │
│    Greenlee (5000) | ENTES (5001) | CIRCUTOR (5002)  │
└──────────────────────────────────────────────────────┘
```

## Component Details

### 1. Unified Measurement API

**Purpose**: Provide a consistent interface for communicating with different ammeter types.

**Key Features**:
- Abstract ammeter-specific details
- Retry logic for robustness
- Connection timeout management
- Error handling and recovery

**Design Pattern**: Facade Pattern - simplifies complex subsystem interactions

**Key Methods**:
- `get_measurement(ammeter_type)` - Single measurement
- `get_measurements_batch(ammeter_type, count, interval)` - Batch measurements
- `test_connection(ammeter_type)` - Connection validation

### 2. Data Collector

**Purpose**: Collect measurements with precise timing control.

**Key Features**:
- Configurable sampling frequency
- Duration-based or count-based collection
- Precise timing maintenance
- Error counting and threshold management

**Design Pattern**: Strategy Pattern - different sampling strategies

**Timing Algorithm**:
```
For each measurement:
  1. Record start time
  2. Request measurement from API
  3. Calculate elapsed time
  4. Sleep for (interval - elapsed) to maintain frequency
```

### 3. Result Analyzer

**Purpose**: Perform comprehensive statistical analysis on collected measurements.

**Statistical Metrics**:
- **Basic**: Mean, Median, Std Dev, Min, Max
- **Advanced**: Skewness, Kurtosis, Confidence Intervals
- **Quality**: Outlier Detection, Normality Testing

**Design Pattern**: Template Method - consistent analysis pipeline

**Analysis Pipeline**:
1. Extract values from measurements
2. Calculate basic statistics
3. Perform advanced analysis
4. Detect outliers
5. Test distribution normality

### 4. Visualizer

**Purpose**: Create visual representations of measurement data.

**Visualization Types**:
- **Time Series**: Shows measurement trends over time
- **Histogram**: Distribution of values with KDE overlay
- **Box Plot**: Statistical summary visualization

**Design Pattern**: Strategy Pattern - different plot types

**Features**:
- High-resolution output (150 DPI)
- Statistical annotations
- Professional styling with seaborn

### 5. Accuracy Assessor

**Purpose**: Compare and rank ammeter accuracy.

**Comparison Methods**:
- **Statistical Comparison**: Mean, std dev, CV across ammeters
- **Consistency Analysis**: Coefficient of variation analysis
- **Precision Ranking**: Rank by precision score
- **Correlation Analysis**: Pearson correlation between ammeters

**Design Pattern**: Strategy Pattern - different comparison strategies

**Precision Score Calculation**:
```
CV = std_dev / mean
Precision Score = 1 / (1 + CV)
```
Lower CV = Higher Precision Score = Better Precision

### 6. Test Framework

**Purpose**: Orchestrate the complete testing process.

**Workflow**:
1. Load and validate configuration
2. Initialize components
3. Collect measurements
4. Analyze results
5. Create visualizations
6. Save results
7. Compare accuracy (if multiple ammeters)

**Error Handling**:
- Configuration validation
- Measurement error recovery
- Graceful degradation
- Comprehensive error reporting

## Data Flow

```
Configuration (YAML)
    ↓
Test Framework Initialization
    ↓
┌─────────────────────────────────────┐
│  For each ammeter type:             │
│  1. Data Collector → Unified API    │
│  2. Unified API → Ammeter Emulator │
│  3. Measurements collected          │
│  4. Result Analyzer processes data  │
│  5. Visualizer creates plots        │
│  6. Results saved to JSON           │
└─────────────────────────────────────┘
    ↓
Accuracy Assessor (if multiple ammeters)
    ↓
Final Results & Comparison
```

## Error Handling Strategy

### Three-Tier Error Handling

1. **Connection Level** (Unified API)
   - Retry with exponential backoff
   - Connection timeout management
   - Graceful failure reporting

2. **Collection Level** (Data Collector)
   - Error counting with threshold
   - Continue on individual failures
   - Abort if too many errors

3. **Framework Level** (Test Framework)
   - Configuration validation
   - Comprehensive error messages
   - Result status tracking

## Configuration Management

### Configuration Structure

```yaml
testing:
  sampling:          # Sampling parameters
    measurements_count: int
    total_duration_seconds: float
    sampling_frequency_hz: float

ammeters:            # Ammeter definitions
  <type>:
    port: int
    command: string

analysis:            # Analysis settings
  statistical_metrics: list
  visualization:
    enabled: bool
    plot_types: list

result_management:   # Result storage
  save_path: string
  save_format: string
```

### Validation Rules

- All required sections must exist
- Ports must be valid (1-65535)
- Sampling parameters must be positive
- Commands must be non-empty strings

## Performance Considerations

### Timing Precision

- Uses `time.time()` for high-resolution timestamps
- Sleep adjustment maintains precise intervals
- Accounts for measurement collection time

### Memory Management

- Measurements stored in lists (efficient for analysis)
- Results serialized to JSON (reduces memory footprint)
- Plots closed after saving (prevents memory leaks)

### Scalability

- Framework supports any number of ammeter types
- Configurable measurement counts
- Efficient statistical calculations using NumPy

## Testing Strategy

### Unit Testing

Each component can be tested independently:
- Unified API: Mock socket connections
- Data Collector: Mock API responses
- Result Analyzer: Known data sets
- Visualizer: Test plot generation

### Integration Testing

End-to-end testing:
1. Start emulators
2. Run framework
3. Verify results
4. Check visualizations

### Error Scenario Testing

- Connection failures
- Invalid configurations
- Missing ammeters
- Network timeouts

## Extensibility Points

### Adding New Ammeter Types

1. Implement emulator (inherit from `AmmeterEmulatorBase`)
2. Add to configuration
3. Framework automatically supports it

### Adding New Analysis Metrics

1. Extend `ResultAnalyzer.analyze()`
2. Add to configuration if needed
3. Update result structure

### Adding New Visualizations

1. Implement plot method in `DataVisualizer`
2. Add to configuration `plot_types`
3. Framework automatically includes it

## Security Considerations

- Local-only connections (localhost)
- No external network access
- Input validation on configuration
- Safe YAML parsing (safe_load)

## Code Quality

### Principles Applied

- **DRY (Don't Repeat Yourself)**: Unified API eliminates duplication
- **Separation of Concerns**: Each component has single responsibility
- **Open/Closed Principle**: Extensible without modification
- **Dependency Inversion**: Depend on abstractions (config-driven)

### Code Organization

- Clear module boundaries
- Consistent naming conventions
- Comprehensive docstrings
- Type hints for clarity

## Future Enhancements

### Potential Additions

1. **Real-time Monitoring**
   - WebSocket connections
   - Live dashboard
   - Streaming visualizations

2. **Database Integration**
   - Historical data storage
   - Query interface
   - Trend analysis

3. **Advanced Analytics**
   - Machine learning anomaly detection
   - Predictive modeling
   - Automated quality assessment

4. **Distributed Testing**
   - Remote ammeter support
   - Network-based collection
   - Centralized result aggregation

## Conclusion

The framework provides a robust, extensible solution for ammeter testing with:
- ✅ All required features implemented
- ✅ All bonus features implemented
- ✅ Comprehensive error handling
- ✅ Professional code quality
- ✅ Extensive documentation
- ✅ Easy extensibility

The modular design ensures the framework can evolve to meet future requirements while maintaining backward compatibility.

