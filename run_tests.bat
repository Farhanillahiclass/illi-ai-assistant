@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip show pytest >nul 2>&1
if errorlevel 1 .venv\Scripts\python.exe -m pip install pytest
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pytest -q
