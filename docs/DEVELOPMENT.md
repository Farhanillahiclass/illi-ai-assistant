# ILLI AI Development Setup

## Supported environment

Use Python 3.10, 3.11, or 3.12.

## Windows

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
illi-ai
```

## macOS and Linux

```console
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
illi-ai
```

## Tests

Focused test run:

```console
ILLI_NO_BROWSER=1 python -m pytest -q
```

On Windows PowerShell:

```powershell
$env:ILLI_NO_BROWSER="1"
python -m pytest -q
```

Set `ILLI_HOME` to a temporary directory so tests do not use personal runtime data.

Windows release checks:

```bat
RUN_ALL_TESTS.bat
```

This script performs syntax, pytest, package build, wheel/sdist installation, CLI smoke, and Windows shortcut checks where supported.

For PyPI OIDC setup and release publishing, see [Trusted Publishing](TRUSTED_PUBLISHING.md).

## Quality expectations

- Add pytest coverage for changed routes and error paths.
- Keep Flask debug mode disabled.
- Preserve `127.0.0.1` as the default bind address.
- Do not log tokens, credentials, private notes, or uploaded document contents.
- Do not commit files under `ILLI_HOME`, `memory/*.json`, or `data/`.
