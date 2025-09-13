#!/bin/bash

# DeepResearchAgent Web Interface Startup Script

echo "🚀 Starting DeepResearchAgent Web Interface..."

# Check if DeepResearchAgent exists
if [ ! -d "DeepResearchAgent" ]; then
    echo "❌ DeepResearchAgent directory not found!"
    echo "Please ensure DeepResearchAgent is in the same directory as this script."
    exit 1
fi

# Check if backend dependencies are installed
if [ ! -d "backend/venv" ] && [ ! -f "backend/requirements.txt" ]; then
    echo "❌ Backend not properly set up!"
    echo "Please run: cd backend && pip install -r requirements.txt"
    exit 1
fi

# Check if frontend dependencies are installed
if [ ! -d "frontend/node_modules" ]; then
    echo "❌ Frontend dependencies not installed!"
    echo "Please run: cd frontend && npm install"
    exit 1
fi

# Function to check if port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        return 0
    else
        return 1
    fi
}

# Check backend port
if check_port 8000; then
    echo "⚠️  Port 8000 is already in use. Please stop the existing service."
    exit 1
fi

# Check frontend port (try 3000, fall back to 3003)
FRONTEND_PORT=3000
if check_port 3000; then
    echo "⚠️  Port 3000 is in use, trying port 3003..."
    FRONTEND_PORT=3003
    if check_port 3003; then
        echo "⚠️  Port 3003 is also in use. Please stop existing services."
        exit 1
    fi
fi

echo "✅ All prerequisites check passed!"
echo ""

# Start backend in background
echo "🔧 Starting FastAPI backend..."
cd backend

# Activate conda environment
echo "🐍 Activating conda environment 'dra'..."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate dra

# Start the backend
python -m app.main &
BACKEND_PID=$!

# Wait for backend to start and initialize
echo "⏳ Waiting for backend to initialize (this may take a moment)..."
sleep 5

# Check if backend started successfully
if ! check_port 8000; then
    echo "❌ Backend failed to start!"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Additional check - wait a bit more for DeepResearchAgent initialization
echo "🧠 Initializing DeepResearchAgent..."
sleep 3

echo "✅ Backend started successfully on http://localhost:8000"
cd ..

# Start frontend in background
echo "🎨 Starting React frontend on port $FRONTEND_PORT..."
cd frontend
PORT=$FRONTEND_PORT BROWSER=none npm start &
FRONTEND_PID=$!

echo ""
echo "🎉 DeepResearchAgent Web Interface is starting up!"
echo ""
echo "📊 Services:"
echo "  • Backend API: http://localhost:8000"
echo "  • API Docs:    http://localhost:8000/docs"
echo "  • Frontend:    http://localhost:$FRONTEND_PORT"
echo "  • WebSocket:   ws://localhost:8000/api/v1/chat/stream"
echo ""
echo "💡 To stop all services, press Ctrl+C or run:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ All services stopped."
    exit 0
}

# Trap signals to cleanup
trap cleanup SIGINT SIGTERM

# Keep script running
echo "🔄 Services are running. Press Ctrl+C to stop."
wait