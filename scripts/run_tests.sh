#!/bin/bash
# Test runner script for Kite Telegram Logger

echo "🧪 Running Kite Telegram Logger Tests"
echo "====================================="

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "❌ pytest not found. Installing test dependencies..."
    pip install -r requirements.txt
fi

# Run tests with coverage
echo "📊 Running tests with coverage..."
pytest tests/ -v --cov=src --cov-report=html --cov-report=term

# Check test results
if [ $? -eq 0 ]; then
    echo "✅ All tests passed!"
    echo "📈 Coverage report generated in htmlcov/"
else
    echo "❌ Some tests failed!"
    exit 1
fi

# Run security check
echo ""
echo "🔍 Running security check..."
python scripts/security_check.py

if [ $? -eq 0 ]; then
    echo "✅ Security check passed!"
else
    echo "❌ Security check failed!"
    exit 1
fi

echo ""
echo "🎉 All checks completed successfully!"
