# Raspberry Pi AI harness example (Week 8)

## Overview
This example shows the simplest **test harness** you can set up on a Raspberry Pi. The harness:

* Installs a Python virtual environment and `pytest`.
* Provides a very small "AI‑generated" module that the harness will load.
* Runs a unit‑test suite that validates the module’s behaviour.
* Reports success/failure and writes logs to the filesystem.

The goal is to give students a clear, minimal starting point for building a CI‑ready test harness.

## Directory layout
```
/home/pi/ai_harness/
├─ run_harness.sh          # Start the harness
├─ app/                    # AI‑generated code (stub)
│   └─ my_app.py
├─ tests/                   # pytest tests for the app
│   └─ test_my_app.py
└─ requirements.txt        # Python deps for the harness
```

## 1. `requirements.txt`
```text
pytest>=8.0
```

## 2. `app/my_app.py`
```python
# app/my_app.py

# A tiny placeholder for AI‑generated code. In a real project this
# would be the module the model produced.

def add(a: int, b: int) -> int:
    """Return the sum of two integers."""
    return a + b
```

## 3. `tests/test_my_app.py`
```python
# tests/test_my_app.py

import pytest
from app.my_app import add

@pytest.mark.parametrize("a,b,expected", [
    (1, 2, 3),
    (0, 0, 0),
    (-1, 1, 0),
])
def test_add(a, b, expected):
    assert add(a, b) == expected
```

## 4. `run_harness.sh`
```bash
#!/usr/bin/env bash
set -euo pipefail

# Create/activate virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# Install harness deps
pip install -r requirements.txt

# Run pytest and capture output
mkdir -p logs
pytest --junitxml=logs/junit.xml --xmlpath=logs/results.xml > logs/pytest.out 2>&1 || true

# Summarize
echo "=== Harness run finished ==="
cat logs/pytest.out
```

## How to use
1. `chmod +x run_harness.sh`
2. `./run_harness.sh` – sets up the environment, installs dependencies, and runs the test suite.
3. Inspect `logs/` for test output, XML reports, and any generated artifacts.

Feel free to replace `my_app.py` and the tests with your real, AI‑generated code and test cases. The harness will adapt automatically.
