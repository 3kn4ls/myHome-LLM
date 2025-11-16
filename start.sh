#!/bin/bash

# Startup script for LLM Chat Application

set -e

echo "🚀 Starting LLM Chat Application..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if Ollama is running
echo "🔍 Checking Ollama status..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Warning: Ollama is not running or not accessible."
    echo "   Please start Ollama and pull a model:"
    echo "   ollama pull llama2"
    echo ""
fi

# Start databases
echo "🗄️  Starting databases..."
docker-compose up -d

# Wait for databases to be ready
echo "⏳ Waiting for databases to be ready..."
sleep 5

# Check database health
echo "🏥 Checking database health..."
docker-compose ps

echo ""
echo "✅ Databases started successfully!"
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Start Backend (in a new terminal):"
echo "   cd backend"
echo "   source .venv/bin/activate  # or .venv\\Scripts\\activate on Windows"
echo "   pip install -r requirements.txt  # if not done already"
echo "   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "2. Start Frontend (in another terminal):"
echo "   cd frontend"
echo "   npm install  # if not done already"
echo "   npm start"
echo ""
echo "3. Access the application:"
echo "   Frontend: http://localhost:4200"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "4. To stop databases:"
echo "   docker-compose down"
echo ""
