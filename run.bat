@echo off
REM Quick launcher script for iRacing Telemetry Application on Windows
REM Usage: run_debug.bat  (for DEBUG mode)
REM        run.bat        (for normal INFO mode)

cd /d "%~dp0"

if "%~n0%"=="run_debug.bat" (
    echo Starting iRacing Telemetry in DEBUG mode...
    set DEBUG=1
    python main.py
) else (
    echo Starting iRacing Telemetry in INFO mode...
    python main.py
)
