#!/bin/bash

# Natural Language Todo List - Test Script
# This script runs the test suite

set -e

echo "🧪 Running Natural Language Todo List Tests..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "❌ pytest not found. Installing..."
    pip install pytest pytest-asyncio
fi

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Run different test suites
echo ""
echo "🏃 Running API Tests..."
python -m pytest tests/test_todo_api.py -v

# Check if there are more test files
if ls tests/test_*.py > /dev/null 2>&1; then
    echo ""
    echo "🏃 Running All Tests..."
    python -m pytest tests/ -v --tb=short
fi

# Test coverage (if coverage is installed)
if command -v coverage &> /dev/null; then
    echo ""
    echo "📊 Running Tests with Coverage..."
    coverage run -m pytest tests/
    coverage report
    coverage html
    echo "📊 Coverage report generated in htmlcov/"
fi

echo ""
echo "✅ Test suite completed!"

# Optional: Run backend health check
echo ""
echo "🔍 Testing backend health (if running)..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is healthy"
    
    # Test basic API endpoints
    echo "🔍 Testing API endpoints..."
    curl -f http://localhost:8000/api/todos/ > /dev/null 2>&1 && echo "✅ Todos endpoint working"
    curl -f http://localhost:8000/config > /dev/null 2>&1 && echo "✅ Config endpoint working"
else
    echo "⚠️  Backend is not running (this is okay for unit tests)"
fi

echo ""
echo "🎉 All tests completed successfully!"
