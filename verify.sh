#!/bin/bash

# Installation verification script
# This script verifies that the application is properly installed and configured

echo "🔍 Verifying Natural Language Todo List Installation..."

# Check if we're in the right directory
if [ ! -f "requirements.txt" ] || [ ! -d "src" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

# Check Python version
echo "🐍 Checking Python version..."
if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    python_version=$(python3 --version)
    echo "✅ $python_version"
else
    echo "❌ Python 3.8+ required"
    exit 1
fi

# Check virtual environment
echo "📦 Checking virtual environment..."
if [ -d ".venv" ]; then
    echo "✅ Virtual environment found"
    source .venv/bin/activate
else
    echo "❌ Virtual environment not found. Run ./setup.sh first"
    exit 1
fi

# Check required packages
echo "📋 Checking required packages..."
packages=("fastapi" "streamlit" "sqlalchemy" "langchain" "pydantic" "python-dotenv")
missing_packages=()

for package in "${packages[@]}"; do
    if python -c "import $package" 2>/dev/null; then
        echo "✅ $package"
    else
        echo "❌ $package missing"
        missing_packages+=("$package")
    fi
done

if [ ${#missing_packages[@]} -ne 0 ]; then
    echo "❌ Missing packages: ${missing_packages[*]}"
    echo "💡 Run: pip install -r requirements.txt"
    exit 1
fi

# Check .env file
echo "🔧 Checking configuration..."
if [ -f ".env" ]; then
    echo "✅ .env file found"
    
    # Check for required environment variables
    if grep -q "OPENROUTER_API_KEY=your_openrouter_api_key_here" .env; then
        echo "⚠️  OpenRouter API key not configured"
        echo "💡 Edit .env file with your actual API key"
    else
        echo "✅ OpenRouter API key configured"
    fi
else
    echo "❌ .env file not found"
    echo "💡 Copy .env.example to .env and configure"
    exit 1
fi

# Check database initialization
echo "🗄️  Checking database..."
if [ -f "src/backend/todos.db" ] || [ -f "todos.db" ]; then
    echo "✅ Database file found"
else
    echo "⚠️  Database not initialized"
    echo "💡 Run database initialization"
    cd src/backend
    python -c "from models.config import init_database; init_database()" 2>/dev/null && echo "✅ Database initialized"
    cd ../..
fi

# Check project structure
echo "📁 Checking project structure..."
required_dirs=("src/backend" "src/frontend" "src/shared" "tests")
required_files=("src/backend/main.py" "src/frontend/app.py" "src/shared/schemas.py")

for dir in "${required_dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "✅ $dir/"
    else
        echo "❌ $dir/ missing"
    fi
done

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ $file missing"
    fi
done

# Test basic imports
echo "🧪 Testing basic imports..."
cd src/backend
if python -c "from main import app; print('Backend imports OK')" 2>/dev/null; then
    echo "✅ Backend imports"
else
    echo "❌ Backend import errors"
fi
cd ../..

cd src/frontend
if python -c "import app; print('Frontend imports OK')" 2>/dev/null; then
    echo "✅ Frontend imports"
else
    echo "❌ Frontend import errors"
fi
cd ../..

# Check scripts
echo "🔧 Checking scripts..."
scripts=("start.sh" "setup.sh" "test.sh")
for script in "${scripts[@]}"; do
    if [ -x "$script" ]; then
        echo "✅ $script (executable)"
    elif [ -f "$script" ]; then
        echo "⚠️  $script (not executable - run: chmod +x $script)"
    else
        echo "❌ $script missing"
    fi
done

echo ""
echo "🎉 Installation verification completed!"
echo ""

# Summary
echo "📋 Quick Start Commands:"
echo "   ./start.sh          # Start the application"
echo "   ./test.sh           # Run tests"
echo "   docker-compose up   # Run with Docker"
echo ""
echo "🌐 Application URLs (when running):"
echo "   Frontend: http://localhost:8501"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "💡 Need help? Check DEPLOYMENT.md for detailed instructions"
