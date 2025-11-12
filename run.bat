@echo off
REM Video Shot Detector - Windows Launcher
REM This script installs dependencies and runs the application

echo.
echo ======================================
echo Video Shot Detector & Frame Viewer
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if requirements are installed
pip list | find "PyQt6" >nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Run the application
echo Starting Video Shot Detector...
echo.
python video_shot_detector_final.py

if errorlevel 1 (
    echo Application encountered an error.
    pause
    exit /b 1
)

pause
