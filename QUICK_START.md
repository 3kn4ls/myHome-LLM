# Quick Start Guide

## Prerequisites Check

```bash
# Check Python version (need 3.11+)
python --version

# Check Node.js version (need 18+)
node --version

# Check Docker
docker --version

# Check if Ollama is installed
ollama --version
```

## One-Time Setup

### 1. Install Ollama and Pull Model
```bash
# Install Ollama from https://ollama.ai
# Then pull a model:
ollama pull llama2
```

### 2. Setup Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### 3. Setup Frontend
```bash
cd frontend
npm install
```

## Daily Development Workflow

### Terminal 1: Start Databases
```bash
./start.sh
# Or manually:
docker-compose up -d
```

### Terminal 2: Start Backend
```bash
cd backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 3: Start Frontend
```bash
cd frontend
npm start
```

### Access Application
- Frontend: http://localhost:4200
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Quick Tests

### Test Backend
```bash
# Health check
curl http://localhost:8000/health

# List tools
curl http://localhost:8000/mcp/tools

# Test MongoDB
curl -X POST http://localhost:8000/mcp/call \
  -H "Content-Type: application/json" \
  -d '{"tool":"mongo.find","params":{"collection":"test","query":{},"limit":1}}'
```

### Test Frontend
1. Open http://localhost:4200
2. Type: "Hello, how are you?"
3. Click Send

## Common Commands

```bash
# Stop databases
docker-compose down

# View database logs
docker-compose logs -f mongo
docker-compose logs -f mysql

# Reset databases (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d

# Rebuild backend after code changes
# (with --reload, this happens automatically)

# Build frontend for production
cd frontend
npm run build
```

## Troubleshooting Quick Fixes

### Ollama not responding
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# List models
ollama list

# Re-pull model if needed
ollama pull llama2
```

### Port already in use
```bash
# Find what's using port 8000
lsof -i :8000
# or
netstat -an | grep 8000

# Kill the process or use a different port
```

### Database connection failed
```bash
# Restart containers
docker-compose restart

# Check container status
docker-compose ps

# View logs
docker-compose logs
```

### Frontend can't connect to backend
1. Check backend is running on port 8000
2. Check CORS settings in backend/app/main.py
3. Clear browser cache
4. Check browser console for errors

## Example Prompts to Try

Once everything is running, try these in the chat:

1. "Hello, can you help me?"
2. "List all users from MongoDB"
3. "Find notes in the MySQL database"
4. "Insert a new user named John with age 25 into MongoDB"
5. "Count how many users exist in the database"

## Quick Architecture Overview

```
User Browser
    ↓ (HTTP)
Angular Frontend (Port 4200)
    ↓ (HTTP REST)
FastAPI Backend (Port 8000)
    ↓ (HTTP)
Ollama LLM (Port 11434)

FastAPI Backend also connects to:
    ↓
MongoDB (Port 27017)
MySQL (Port 3306)
```

## Getting Help

- Backend logs: Check the terminal where uvicorn is running
- Frontend logs: Check browser console (F12)
- Database logs: `docker-compose logs`
- API docs: http://localhost:8000/docs
- Main README: [README.md](README.md)
