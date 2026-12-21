# Contributing to ILLI

## Development setup

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install pytest build twine
```

## Validation

```bat
run_tests.bat
```

Keep changes focused, add tests for behavior changes, and do not commit local runtime data or credentials.
