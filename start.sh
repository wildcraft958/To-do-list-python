#!/bin/bash

# Natural Language Todo List - Startup Script
# This script starts both the backend and frontend servers

set -e

echo "🚀 Starting Natural Language Todo List Application..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env file with your OpenRouter API key before running again."
    exit 1
fi

# Load environment variables
set -a  # automatically export all variables
source .env
set +a  # stop automatically exporting

# Add current directory to Python path
export PYTHONPATH="${PWD}:${PYTHONPATH}"

# Check if OpenRouter API key is set
if [ -z "$OPENROUTER_API_KEY" ] || [ "$OPENROUTER_API_KEY" = "your_openrouter_api_key_here" ]; then
    echo "❌ OPENROUTER_API_KEY not set in .env file"
    echo "💡 Please get your API key from https://openrouter.ai and update .env"
    exit 1
fi

# Initialize database
echo "🗄️  Initializing database..."
python -c "from src.backend.models.config import init_database; init_database()"

# Start backend server in background
echo "🔧 Starting FastAPI backend server..."
uvicorn src.backend.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend is running
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend server is running"
else
    echo "❌ Backend server failed to start"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Start frontend server
echo "🎨 Starting Streamlit frontend..."
streamlit run src/frontend/app.py --server.port 8501 --server.address 0.0.0.0 &
FRONTEND_PID=$!

# Wait for frontend to start
echo "⏳ Waiting for frontend to start..."
sleep 5

echo "🎉 Application started successfully!"
echo ""
echo "📍 Access the application at:"
echo "   Frontend: http://localhost:8501"
echo "   Backend API: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo ""
echo "💡 To stop the application, press Ctrl+C"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping application..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "👋 Application stopped"
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
