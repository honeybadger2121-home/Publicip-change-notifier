@echo off
REM Public IP Monitor - Windows Batch Script
REM This script provides easy commands to run the IP monitor

echo Public IP Change Notifier
echo ========================

if "%1"=="install" goto install
if "%1"=="test" goto test
if "%1"=="check" goto check
if "%1"=="monitor" goto monitor
if "%1"=="status" goto status
goto help

:install
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Please copy .env.example to .env and configure your settings
echo Then run: monitor.bat test
goto end

:test
echo Testing email configuration...
python ip_monitor.py --test-email
goto end

:check
echo Checking IP once...
python ip_monitor.py --check-once
goto end

:monitor
echo Starting continuous monitoring...
echo Press Ctrl+C to stop
python ip_monitor.py
goto end

:status
echo Current status...
python ip_monitor.py --status
goto end

:help
echo Usage: monitor.bat [command]
echo.
echo Commands:
echo   install  - Install Python dependencies
echo   test     - Send test email
echo   check    - Check IP address once
echo   monitor  - Start continuous monitoring
echo   status   - Show current status
echo.
echo Examples:
echo   monitor.bat install
echo   monitor.bat test
echo   monitor.bat check
echo   monitor.bat monitor
goto end

:end