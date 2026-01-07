# Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
```

## Run Tests

### Option 1: Run All Tests (Recommended)

```bash
python run_tests.py
```

This will:
- Start all ammeter emulators automatically
- Run tests on Greenlee, ENTES, and CIRCUTOR
- Generate statistical analysis
- Create visualizations
- Compare accuracy
- Save results to `results/` directory

### Option 2: Test Single Ammeter

```bash
python run_tests.py --ammeter greenlee
python run_tests.py --ammeter entes
python run_tests.py --ammeter circutor
```

### Option 3: Custom Configuration

```bash
python run_tests.py --config path/to/config.yaml
```

## View Results

### JSON Results
Results are saved in `results/{test_id}.json`

### Visualizations
Plots are saved in `results/plots/{test_id}/`:
- `time_series.png` - Measurements over time
- `histogram.png` - Value distribution
- `box_plot.png` - Statistical summary

## Configuration

Edit `config/test_config.yaml` to adjust:
- Number of measurements
- Test duration
- Sampling frequency
- Visualization settings

## Troubleshooting

**Port already in use?**
```bash
# Kill existing processes
# Windows:
netstat -ano | findstr :5000
taskkill /PID <pid> /F

# Linux/Mac:
lsof -i :5000
kill -9 <pid>
```

**Import errors?**
Make sure you're in the project root directory:
```bash
cd /path/to/Test_QA
python run_tests.py
```

## What's Implemented

✅ Unified Measurement API
✅ Configurable Sampling
✅ Statistical Analysis (mean, median, std dev, min, max)
✅ Advanced Analysis (skewness, kurtosis, outliers, normality)
✅ Result Management (UUID, metadata, JSON storage)
✅ Accuracy Assessment (comparison, ranking, correlation)
✅ Visualization (time series, histogram, box plot)
✅ Error Handling
✅ Configuration-Driven Testing

## Documentation

- Full documentation: `TESTING_FRAMEWORK_README.md`
- Design details: `DESIGN_DOCUMENTATION.md`
- Setup guide: `SETUP.md`

