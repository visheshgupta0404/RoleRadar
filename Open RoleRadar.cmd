@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo RoleRadar needs its Python environment. Follow the setup in README.md.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m jsi.launcher
if errorlevel 1 pause
