@echo off
cd /d "%~dp0"
python local_agent.py
if errorlevel 1 (
  echo.
  echo Check that Python and dependencies are installed. See README_AR.txt
  pause
)
