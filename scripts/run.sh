#!/bin/bash

# Kite Trade Logger Runner Script with python-telegram-bot

echo "🚀 Kite Trade Logger with python-telegram-bot"
echo "============================================"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed or not in PATH"
    exit 1
fi

# Check if requirements are installed
echo "📦 Checking dependencies..."
if ! python3 -c "import kiteconnect, telegram" 2>/dev/null; then
    echo "📦 Installing requirements..."
    pip3 install -r requirements.txt
    
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        echo "Please run: pip3 install -r requirements.txt"
        exit 1
    fi
fi

# Check if config exists
if [ ! -f "config.json" ]; then
    echo "⚠️  Config file not found."
    echo "Would you like to run the complete setup? (y/n)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        python3 install.py
    else
        echo "📝 Please create config.json or run: python3 install.py"
    fi
    exit 0
fi

# Test configuration
echo "🔧 Testing configuration..."
if python3 -c "from config_helper import ConfigHelper; helper = ConfigHelper(); helper.load_config()" 2>/dev/null; then
    echo "✅ Configuration looks good"
else
    echo "⚠️  Configuration issues detected. Running diagnostics..."
    python3 config_helper.py
    exit 1
fi

# Show options
echo ""
echo "🚀 Choose your launcher:"
echo "1. Lightweight Trade Logger (RECOMMENDED - No connection issues)"
echo "2. Optimized Trade Logger (Advanced with fixed pools)"
echo "3. Basic Trade Logger (Original)"
echo "4. Advanced Trade Logger (Full features)"
echo "5. Portfolio Monitor"
echo "6. Interactive Launcher"
echo ""
read -p "Enter your choice (1-6): " choice

case $choice in
    1)
        echo "💫 Starting Lightweight Trade Logger (Most Reliable)..."
        python3 lightweight_trade_logger.py
        ;;
    2)
        echo "⚙️ Starting Optimized Trade Logger..."
        python3 optimized_trade_logger.py
        ;;
    3)
        echo "🔔 Starting Basic Trade Logger..."
        python3 trade_logger.py
        ;;
    4)
        echo "🚀 Starting Advanced Trade Logger..."
        python3 advanced_trade_logger.py
        ;;
    5)
        echo "📊 Starting Portfolio Monitor..."
        python3 portfolio_monitor.py
        ;;
    6)
        echo "🎯 Starting Interactive Launcher..."
        python3 launcher.py
        ;;
    *)
        echo "❌ Invalid choice. Starting Lightweight Trade Logger (safest option)..."
        python3 lightweight_trade_logger.py
        ;;
esac
