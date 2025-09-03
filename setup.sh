#!/bin/bash

# Natural Language Todo List - Setup Script
# This script sets up the development environment

set -e

echo "🚀 Setting up Natural Language Todo List Application..."

# Check Python version
echo "🐍 Checking Python version..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
required_version="3.8"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    echo "❌ Python 3.8+ is required. Found: $python_version"
    exit 1
fi

echo "✅ Python $python_version found"

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "⚠️  Virtual environment already exists. Removing..."
    rm -rf .venv
fi

python3 -m venv .venv
echo "✅ Virtual environment created"

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo "✅ Dependencies installed successfully"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your OpenRouter API key"
else
    echo "✅ .env file already exists"
fi

# Initialize database
echo "🗄️  Initializing database..."
cd src/backend
python -c "from models.config import init_database; init_database()"
cd ../..
echo "✅ Database initialized"

# Run tests to verify setup
echo "🧪 Running basic tests..."
if command -v pytest &> /dev/null; then
    python -m pytest tests/test_todo_api.py::TestTodoEndpoints::test_get_empty_todos -v
    echo "✅ Basic tests passed"
else
    echo "⚠️  pytest not found, skipping tests"
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your OpenRouter API key"
echo "2. Run ./start.sh to start the application"
echo ""
echo "📚 Quick start:"
echo "   ./start.sh          # Start the application"
echo "   ./test.sh           # Run tests"
echo "   docker-compose up   # Run with Docker"
echo ""
echo "🔗 Links:"
echo "   OpenRouter: https://openrouter.ai/"
echo "   Documentation: README.md"
echo "   GitHub: https://github.com/wildcraft958/To-do-list-python"
