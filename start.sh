#!/bin/bash

# IoT Platform Startup Script
# Usage: ./start.sh [dev|prod|docker]

set -e

MODE=${1:-dev}

echo "🚀 Starting IoT Platform in $MODE mode..."

case $MODE in
    dev)
        echo "📦 Starting development servers..."
        
        # Start backend
        echo "🐍 Starting Python backend..."
        cd backend
        if [ ! -d "venv" ]; then
            echo "Creating virtual environment..."
            python3 -m venv venv
        fi
        source venv/bin/activate
        pip install -r requirements.txt
        
        # Start backend in background
        uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
        BACKEND_PID=$!
        echo "Backend started (PID: $BACKEND_PID)"
        cd ..
        
        # Start frontend
        echo "⚛️  Starting React frontend..."
        cd frontend
        if [ ! -d "node_modules" ]; then
            echo "Installing npm dependencies..."
            npm install
        fi
        npm run dev &
        FRONTEND_PID=$!
        echo "Frontend started (PID: $FRONTEND_PID)"
        cd ..
        
        echo ""
        echo "✅ Development servers started!"
        echo "   Backend:  http://localhost:8000"
        echo "   Frontend: http://localhost:3000"
        echo "   API Docs: http://localhost:8000/docs"
        echo ""
        echo "Press Ctrl+C to stop all servers..."
        
        # Wait and cleanup
        trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
        wait
        ;;
        
    prod)
        echo "🏭 Building for production..."
        
        # Build frontend
        echo "Building frontend..."
        cd frontend
        npm ci
        npm run build
        cd ..
        
        # Build backend (no build step needed for Python)
        echo "Production build complete!"
        echo "Use 'docker-compose up -d' to run in production"
        ;;
        
    docker)
        echo "🐳 Starting with Docker Compose..."
        docker-compose up -d
        
        echo ""
        echo "✅ Docker containers started!"
        echo "   Backend:  http://localhost:8000"
        echo "   Frontend: http://localhost:3000"
        echo ""
        echo "Use 'docker-compose logs -f' to view logs"
        echo "Use 'docker-compose down' to stop"
        ;;
        
    *)
        echo "Usage: $0 [dev|prod|docker]"
        echo ""
        echo "  dev    - Start development servers"
        echo "  prod   - Build for production"
        echo "  docker - Start with Docker Compose"
        exit 1
        ;;
esac
