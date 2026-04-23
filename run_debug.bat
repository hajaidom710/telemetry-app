@echo off
REM Quick launcher script for iRacing Telemetry Application in DEBUG mode

cd /d "%~dp0"

echo Starting iRacing Telemetry in DEBUG mode...
set DEBUG=1
python main.py
pause
