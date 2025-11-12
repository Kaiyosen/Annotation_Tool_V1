#!/bin/bash

# Video Shot Detector - Mac/Linux Launcher
# This script installs dependencies and runs the application

echo ""
echo "======================================"
echo "Video Shot Detector & Frame Viewer"
echo "======================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ using:"
    echo "  macOS: brew install python3"
    echo "  Ubuntu/Debian: sudo apt-get install python3"
    echo "  CentOS: sudo yum install python3"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created!"
fi

# Activate virtual environment
source venv/bin/activate

# Check if requirements are installed
if ! pip list | grep -q PyQt6; then
    echo "Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies"
        exit 1
    fi
fi

# Run the application
echo "Starting Video Shot Detector..."
echo ""
python video_shot_detector_final.py

if [ $? -ne 0 ]; then
    echo "Application encountered an error."
    exit 1
fi
