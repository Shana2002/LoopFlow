@echo off
setlocal
title Launch Chrome with Remote Debugging
echo ======================================================================
echo           Launch Google Chrome for Facebook Automation
echo ======================================================================
echo.
echo Please choose how you want to launch Chrome:
echo.
echo [1] Launch Dedicated Facebook Profile (Recommended)
echo     - Runs on port 9222 with its own profile folder (./chrome_fb_profile)
echo     - Doesn't interfere with your normal Chrome tabs
echo     - You only log in to Facebook once; your login stays saved forever
echo.
echo [2] Launch Existing Default Profile with Debugging Port 9222
echo     - Closes running Chrome and re-opens it with port 9222 enabled
echo     - Uses your existing Chrome cookies, extensions, and logins directly
echo.

set /p choice="Enter your choice (1 or 2) [default: 1]: "
if "%choice%"=="" set choice=1

set CHROME_EXE=C:\Program Files\Google\Chrome\Application\chrome.exe
if not exist "%CHROME_EXE%" (
    set CHROME_EXE=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe
)

if not exist "%CHROME_EXE%" (
    echo [ERROR] Google Chrome was not found at standard locations.
    echo Please check where chrome.exe is installed.
    pause
    exit /b 1
)

if "%choice%"=="1" (
    echo.
    echo Starting Chrome with dedicated profile on port 9222...
    start "" "%CHROME_EXE%" --remote-debugging-port=9222 --user-data-dir="%~dp0chrome_fb_profile" --no-first-run --no-default-browser-check "https://www.facebook.com"
    echo Chrome started successfully!
    echo.
    echo NOTE: If this is your first time, please log into Facebook in the opened browser window.
    echo Keep the Chrome window open while running the upload tool.
    echo.
    pause
    exit /b 0
)

if "%choice%"=="2" (
    echo.
    echo Closing active Chrome instances...
    taskkill /F /IM chrome.exe >nul 2>&1
    timeout /t 2 >nul
    echo Restarting your default Chrome on port 9222...
    start "" "%CHROME_EXE%" --remote-debugging-port=9222 "https://www.facebook.com"
    echo Chrome restarted with port 9222!
    echo Keep this Chrome window open while running the upload tool.
    echo.
    pause
    exit /b 0
)

echo Invalid choice.
pause
