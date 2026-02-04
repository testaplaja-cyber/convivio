#!/bin/bash

# Script to run CONVIVIO on macOS with two clicks
# Place in the root of the CONVIVIO project directory

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the project directory
cd "$SCRIPT_DIR"

# Activate the virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Virtual environment not found. Please install it first."
    echo "Run: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
    read -p "Press Enter to exit..."
    exit 1
fi

# Run the game
python main.py

# Keep the terminal open if there's an error
if [ $? -ne 0 ]; then
    echo ""
    echo "Error running the game. Check the output above."
    read -p "Press Enter to exit..."
fi
