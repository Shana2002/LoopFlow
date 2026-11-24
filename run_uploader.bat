@echo off
setlocal
title Facebook Page Video Uploader
cd /d "%~dp0"

echo ======================================================================
echo              Facebook Page Video Uploader (Browser Automation)
echo ======================================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python 3 from https://www.python.org/
    pause
    exit /b 1
)

:: Check dependencies
python -c "import playwright" >nul 2>&1
if %errorlevel% neq 0 (
    echo [*] Installing required packages (Playwright)...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies.
        pause
        exit /b 1
    )
)

:: If a file is dragged and dropped onto the bat file
if not "%~1"=="" (
    echo [*] Detected dragged file: %~1
    python fb_uploader.py --video "%~1"
    goto finish
)

:: Normal interactive run
python fb_uploader.py

:finish
echo.
pause
