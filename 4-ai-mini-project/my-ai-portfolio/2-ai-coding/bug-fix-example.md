# 2. AI Coding & Debugging Sample

## Context
While building the end-to-end Streamlit smoke test (`tests/test_app_smoke.py`) for **Inventory Reorder Advisor**, the initial test failed during `pytest -v` execution even though `app.py` existed in the project root.

---

## Buggy Code (`tests/test_app_smoke.py`, Initial Version)
```python
from streamlit.testing.v1 import AppTest


def test_tc18_streamlit_app_end_to_end_smoke() -> None:
    at = AppTest.from_file("app.py", default_timeout=15)
    at.run()
    assert not at.exception
```

---

## How the Bug Was Discovered
Running `pytest -v` produced a failure (`1 failed, 20 passed`):
```text
FileNotFoundError: AppTest script not found at
C:\Users\jesin\OneDrive\Desktop\ai-project\tests\app.py.
Relative paths are resolved against the file that calls AppTest.from_file().
```
`AppTest.from_file("app.py")` does **not** resolve relative to the current working directory (`ai-project/`); Streamlit resolves relative paths relative to the calling test file (`tests/test_app_smoke.py`), causing it to look for `tests/app.py`.

---

## Corrected Code (`tests/test_app_smoke.py`)
```python
from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_tc18_streamlit_app_end_to_end_smoke() -> None:
    """TC-18: App boots cleanly, loads sample CSV, recalculates buffer, and navigates all sections."""
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception
```

---

## Verification After Fix
Re-running `pytest -v` resolved the failure cleanly: **21 / 21 tests passed in 4.74s**.
