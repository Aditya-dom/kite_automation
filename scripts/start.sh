#!/bin/bash
# Start script for Kite Telegram Logger

echo "🚀 Starting Kite Telegram Logger..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
fi

# Run the main application
python src/core/integrated_kite_system.py
