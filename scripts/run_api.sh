#!/bin/bash

# Script to run the OCR API server

echo "Starting OCR API Server..."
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

# Run the API
echo ""
echo "API will be available at: http://localhost:8000"
echo "API docs available at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload