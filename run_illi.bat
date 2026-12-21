@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r requirements.txt
)
if exist "src\illi_ai\app.py" (
  set "PYTHONPATH=%~dp0src"
  .venv\Scripts\python.exe -m illi_ai
) else (
  .venv\Scripts\python.exe app.py
)
if errorlevel 1 pause
