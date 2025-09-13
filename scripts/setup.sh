#!/bin/bash
# Setup script for Kite Telegram Logger

echo "🔧 Setting up Kite Telegram Logger..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p logs data/trades data/portfolio data/screenshots

# Copy example config
if [ ! -f "config/config.json" ]; then
    cp config/config.example.json config/config.json
    echo "📝 Please edit config/config.json with your credentials"
fi

echo "✅ Setup complete!"
echo "📝 Don't forget to:"
echo "   1. Edit config/config.json with your credentials"
echo "   2. Run 'source venv/bin/activate' to activate virtual environment"
echo "   3. Run './scripts/start.sh' to start the application"
