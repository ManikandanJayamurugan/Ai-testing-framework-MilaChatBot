# Configuration Guide

This document explains how to configure the AI Testing Framework.

## Environment Variables

Configuration is managed through environment variables. All settings have sensible defaults, so this file is optional.

### RAG Endpoint Configuration

```powershell
# Set the RAG endpoint URL 
$env:RAG_ENDPOINT = "Staging"

# Set request timeout in seconds (default: 10)
$env:RAG_TIMEOUT = "10"

# Set number of retries for failed requests (default: 0)
$env:RAG_RETRIES = "0"
```

### Test Data Configuration

```powershell
# Set path to test data file (default: data/Sriya_RAG.xlsx)
$env:TEST_DATA_FILE = "path/to/test_cases.xlsx"
```

### Excel Output Configuration

```powershell
# Write test results back to Excel file (default: true)
$env:OUTPUT_RESULTS_TO_EXCEL = "true"

# Column letter for results in Excel (default: E)
$env:RESULTS_COLUMN = "E"
```

### Logging & Debug

```powershell
# Log level (default: INFO)
$env:LOG_LEVEL = "DEBUG"

# Log file path (default: tests/pytest.log)
$env:LOG_FILE = "custom_log.txt"

# Print configuration on startup (default: false)
$env:DEBUG = "true"
```

### Debug Mode

```powershell
# Print configuration on startup (default: false)
$env:DEBUG = "true"
```

## Quick Setup Examples

### Example 1: Default Testing (localhost RAG endpoint)

```powershell
# Use default settings - RAG endpoint at http://localhost:8002/chat
pytest tests/test_basic.py -v -s
```

### Example 2: Custom RAG Endpoint

```powershell
# Set custom endpoint
$env:RAG_ENDPOINT = "http://192.168.1.100:5000/chat"

# Run tests
pytest tests/test_basic.py -v -s
```

### Example 3: Increased Timeout

```powershell
# Set longer timeout for slow environments
$env:RAG_TIMEOUT = "30"

# Run tests
pytest tests/test_basic.py -v -s
```

### Example 4: Run with Debug Output

```powershell
# Enable debug to see configuration
$env:DEBUG = "true"

# Run tests with verbose output
pytest tests/test_basic.py -vv -s
```
```

## Configuration File (Future)

For larger teams, you can create a `.env` file in the project root:

```env
RAG_ENDPOINT=http://localhost:8002/chat
RAG_TIMEOUT=10
MOCK_RAG=false
CASE_SENSITIVE_MATCHING=false
DEBUG=false
```

Then load it in your test session (requires `python-dotenv` package):

```python
from dotenv import load_dotenv
load_dotenv()
```

## Modifying Mock Responses

Edit `core/config.py` to customize mock responses:

```python
MOCK_RESPONSES = {
    "guide": "Your custom response for 'guide' keyword",
    "capital": "Your custom response for 'capital' keyword",
    "default": "Fallback response for unmatched queries"
}
```

## Dynamic Configuration

To override configuration programmatically in tests:

```python
import os
from core import config

# Override at runtime
os.environ['RAG_ENDPOINT'] = 'http://new-endpoint:8080/api'

# Reload config (if needed)
from importlib import reload
reload(config)
```

## Verification

To verify current configuration, run with DEBUG enabled:

```powershell
$env:DEBUG = "true"
pytest tests/test_basic.py -v -s
```

This will print:
```
============================================================
CONFIG LOADED:
PROJECT_ROOT: c:\Users\Hxtreme\ai-testing-framework
TEST_DATA_FILE: c:\Users\Hxtreme\ai-testing-framework\data\Sriya_RAG.xlsx
RAG_ENDPOINT: http://localhost:8002/chat
MOCK_MODE: False
CASE_SENSITIVE: False
============================================================
```
