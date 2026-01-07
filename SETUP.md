# Project Setup Guide

## Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

## Installation Steps

### 1. Install Dependencies

Install all required packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

This will install:
- numpy >= 1.21.0
- scipy >= 1.7.0
- matplotlib >= 3.4.0
- seaborn >= 0.11.0
- pyyaml >= 6.0
- pandas >= 1.3.0

### 2. Verify Project Structure

Make sure your project has the following structure:
```
Test_QA/
├── Ammeters/
│   ├── __init__.py
│   ├── base_ammeter.py
│   ├── Circutor_Ammeter.py
│   ├── client.py
│   ├── Entes_Ammeter.py
│   └── Greenlee_Ammeter.py
├── Utiles/
│   ├── __init__.py
│   └── Utils.py
├── main.py
├── requirements.txt
└── README.md
```

### 3. Run the Project

Execute the main script:

```bash
python main.py
```

## Configuration

### Port Configuration

The ammeters are configured to run on the following ports:
- **Greenlee**: Port 5000
- **ENTES**: Port 5001
- **CIRCUTOR**: Port 5002

### Command Formats

Each ammeter expects specific command formats:
- **Greenlee**: `MEASURE_GREENLEE -get_measurement`
- **ENTES**: `MEASURE_ENTES -get_data`
- **CIRCUTOR**: `MEASURE_CIRCUTOR -get_measurement -current`

## Troubleshooting

### Port Already in Use

If you get an error that a port is already in use:
1. Check if another instance is running: `netstat -ano | findstr :5000` (Windows) or `lsof -i :5000` (Linux/Mac)
2. Kill the process using that port
3. Or change the port numbers in `main.py`

### Import Errors

If you get import errors:
1. Make sure you're running from the project root directory
2. Verify that `__init__.py` files exist in `Ammeters/` and `Utiles/` directories
3. Check that all Python files are in the correct directories

### Module Not Found

If Python can't find modules:
1. Ensure you're in the correct directory (project root)
2. Verify Python path includes the project directory
3. Try running: `python -m main` instead of `python main.py`

