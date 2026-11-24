@echo off
title Facebook Video Studio Dashboard
cd /d "%~dp0"

echo =================================================================
echo        Launching Facebook Video Studio Dashboard (UI)
echo =================================================================
echo.

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

echo [*] Starting local automation dashboard at http://localhost:5000 ...
python app.py

pause
