#!/bin/bash

# Script to run the OCR Dashboard

echo "Starting OCR Dashboard..."
echo "================================"

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Install dependencies if needed
if [ ! -d "venv" ] && [ ! -f ".venv_installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch .venv_installed
fi

# Run the dashboard
echo ""
echo "Dashboard will be available at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the dashboard"
echo ""

streamlit run src/dashboard/app.py