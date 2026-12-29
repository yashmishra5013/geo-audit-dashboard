@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m pip --version >nul 2>&1
if errorlevel 1 (
  if exist .venv rmdir /s /q .venv
  py -3.12 -m venv .venv 2>nul || py -3 -m venv .venv 2>nul || python -m venv .venv
)
.venv\Scripts\python.exe -m pip install -q -r requirements.txt
if errorlevel 1 (
  echo Install failed. Move this folder out of OneDrive and run again.
  pause
  exit /b 1
)
start "" http://localhost:8000
.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
pause
