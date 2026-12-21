@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 (
    echo Failed to create .venv. Install Python 3.10, 3.11, or 3.12 and try again.
    exit /b 1
  )
)

".venv\Scripts\python.exe" -m pip install -e ".[test]"
if errorlevel 1 (
  echo Failed to install the project and test dependencies.
  exit /b 1
)

".venv\Scripts\python.exe" "scripts\run_all_tests.py"
exit /b %ERRORLEVEL%
