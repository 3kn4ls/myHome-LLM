# LLM Chat Application with MCP

A full-stack web application that enables interaction with a locally hosted LLM (Ollama) through an Angular frontend and FastAPI backend, with integrated Model Context Protocol (MCP) for orchestrating database operations on MongoDB and MySQL.

## 🏗️ Architecture

```
[Angular Frontend] <--HTTP--> [FastAPI Backend (MCP + LLM Proxy)] <--HTTP--> [Ollama LLM]
                                              |
                                              +--> [MongoDB] (via MCP Tools)
                                              |
                                              +--> [MySQL] (via MCP Tools)
```

### Components

1. **Angular Frontend**: User interface for sending prompts and displaying LLM responses
2. **FastAPI Backend**: REST API server that:
   - Proxies requests to Ollama LLM
   - Acts as MCP orchestrator
   - Manages tool registration and execution
3. **Ollama**: Local LLM runtime (runs models like llama2, mistral, etc.)
4. **MongoDB**: NoSQL database for document-based operations
5. **MySQL**: Relational database for structured data operations

## 📋 Prerequisites

### Required Software

- **Python 3.11+** - Backend runtime
- **Node.js 18+** and **npm** - Frontend build tools
- **Docker & Docker Compose** - For running databases
- **Ollama** - Local LLM runtime ([Installation Guide](https://ollama.ai))

### Hardware Requirements

- **Minimum**: 16GB RAM, 4-core CPU (for small 7B models)
- **Recommended**: 32GB RAM, 8-core CPU, GPU with 8GB+ VRAM
- **Disk Space**: ~20GB for models and dependencies

## 🚀 Quick Start

### 1. Install Ollama and Pull a Model

```bash
# Install Ollama (follow instructions at https://ollama.ai)

# Pull a model (choose based on your hardware)
ollama pull llama2        # 7B model (recommended for testing)
# or
ollama pull mistral       # Alternative 7B model
# or
ollama pull llama2:13b    # Larger model (requires more RAM)

# Verify Ollama is running
curl http://localhost:11434/api/tags
```

### 2. Start Databases

```bash
# Start MongoDB and MySQL with Docker Compose
docker-compose up -d

# Verify databases are running
docker-compose ps
```

### 3. Set Up Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from example)
cp .env.example .env

# Edit .env if needed (default values should work for local development)

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 4. Set Up Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will be available at: `http://localhost:4200`

## 📁 Project Structure

```
myHome-LLM/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── api/                 # API routes
│   │   ├── mcp/
│   │   │   ├── server.py        # MCP registry and dispatcher
│   │   │   └── tools/
│   │   │       ├── mongo_tool.py  # MongoDB operations
│   │   │       └── mysql_tool.py  # MySQL operations
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic models
│   │   ├── db/                  # Database connections
│   │   └── services/            # Business logic
│   ├── requirements.txt         # Python dependencies
│   └── .env.example            # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   └── chat/       # Chat UI component
│   │   │   ├── services/
│   │   │   │   └── api.service.ts  # HTTP service
│   │   │   └── models/
│   │   │       └── api.models.ts   # TypeScript interfaces
│   │   ├── index.html
│   │   ├── main.ts
│   │   └── styles.scss
│   ├── package.json
│   └── angular.json
├── mysql-init/
│   └── 01-init.sql             # MySQL initialization script
├── docker-compose.yml          # Database orchestration
└── README.md
```

## 🔧 Configuration

### Backend Environment Variables

Edit `backend/.env`:

```bash
# Ollama Configuration
OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=llama2

# MongoDB Configuration
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=demo_db

# MySQL Configuration
MYSQL_URL=mysql+aiomysql://root:rootpwd@localhost:3306/demo
```

### Frontend Configuration

Edit `frontend/src/app/services/api.service.ts` to change the backend URL if needed (default: `http://localhost:8000`).

## 🛠️ Available MCP Tools

The backend exposes the following database tools through MCP:

### MongoDB Tools

1. **mongo.find** - Find documents in a collection
   - Parameters: `collection`, `query`, `limit`, `skip`

2. **mongo.insert_one** - Insert a single document
   - Parameters: `collection`, `document`

3. **mongo.insert_many** - Insert multiple documents
   - Parameters: `collection`, `documents`

4. **mongo.update_one** - Update a single document
   - Parameters: `collection`, `query`, `update`

5. **mongo.delete_one** - Delete a single document
   - Parameters: `collection`, `query`

6. **mongo.count_documents** - Count matching documents
   - Parameters: `collection`, `query`

### MySQL Tools

1. **mysql.query_one** - Execute query, return single row
   - Parameters: `sql`, `values`

2. **mysql.query_many** - Execute query, return multiple rows
   - Parameters: `sql`, `values`, `limit`

3. **mysql.execute** - Execute statement (INSERT/UPDATE/DELETE)
   - Parameters: `sql`, `values`

4. **mysql.execute_many** - Execute statement with multiple value sets
   - Parameters: `sql`, `values_list`

## 📖 Usage Examples

### Using the Chat Interface

1. Open the frontend at `http://localhost:4200`
2. Type a message like: "Find all users in MongoDB"
3. The LLM will interpret your request and may call appropriate tools
4. Results will be displayed in the chat interface

### Direct Tool Testing (API)

Test tools directly using curl:

```bash
# Health check
curl http://localhost:8000/health

# List available tools
curl http://localhost:8000/mcp/tools

# Insert a MongoDB document
curl -X POST http://localhost:8000/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "mongo.insert_one",
    "params": {
      "collection": "users",
      "document": {"name": "Alice", "age": 30}
    }
  }'

# Query MongoDB
curl -X POST http://localhost:8000/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "mongo.find",
    "params": {
      "collection": "users",
      "query": {},
      "limit": 10
    }
  }'

# Query MySQL
curl -X POST http://localhost:8000/mcp/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "mysql.query_many",
    "params": {
      "sql": "SELECT * FROM users WHERE age > :min_age",
      "values": {"min_age": 25},
      "limit": 10
    }
  }'

# Generate text with LLM
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Find users older than 30 in the database",
    "max_tokens": 256
  }'
```

### Example LLM Prompts

Try these prompts in the chat interface:

- "List all notes from the MySQL database"
- "Find users in MongoDB whose age is greater than 25"
- "Insert a new note with title 'Test' and body 'Hello World' into MySQL"
- "Count how many users are in the MongoDB collection"
- "Show me the first 5 users from the database"

## 🧪 Testing

### Backend Testing

```bash
cd backend

# Run health check
curl http://localhost:8000/health

# Test Ollama connection
curl http://localhost:11434/api/tags

# Test database connections
docker-compose ps
```

### Frontend Testing

```bash
cd frontend

# Run tests (when configured)
npm test

# Build for production
npm run build
```

## 🔍 Troubleshooting

### Ollama Issues

**Problem**: "Cannot connect to Ollama"

**Solutions**:
- Verify Ollama is running: `curl http://localhost:11434/api/tags`
- Check if the model is downloaded: `ollama list`
- Restart Ollama service

### Database Connection Issues

**Problem**: Cannot connect to MongoDB/MySQL

**Solutions**:
- Check containers are running: `docker-compose ps`
- Restart containers: `docker-compose restart`
- Check logs: `docker-compose logs mongo` or `docker-compose logs mysql`
- Verify ports are not in use: `lsof -i :27017` or `lsof -i :3306`

### Frontend Issues

**Problem**: CORS errors in browser console

**Solutions**:
- Verify backend is running on port 8000
- Check CORS configuration in `backend/app/main.py`
- Clear browser cache and reload

### Backend Issues

**Problem**: Import errors or module not found

**Solutions**:
- Activate virtual environment: `source .venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.11+)

## 🔐 Security Notes

**⚠️ This is a development-only setup. DO NOT use in production without implementing:**

- Authentication and authorization
- Input validation and sanitization
- SQL injection protection (use parameterized queries)
- Rate limiting
- HTTPS/TLS encryption
- Environment variable protection
- Database access controls
- API key management for LLM services

## 🚧 Future Enhancements

- [ ] Add user authentication (OAuth2/JWT)
- [ ] Implement conversation history persistence
- [ ] Add vector database for RAG (Retrieval Augmented Generation)
- [ ] Support for multiple LLM models
- [ ] Real-time streaming responses
- [ ] Tool sandboxing and resource limits
- [ ] Observability (Prometheus, Grafana)
- [ ] Response caching
- [ ] Token usage tracking and cost management
- [ ] Advanced error handling and retry logic

## 📝 API Documentation

Once the backend is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📄 License

This project is for educational and development purposes.

## 🙋 Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation at `/docs`
- Check Ollama documentation: https://ollama.ai
- Review FastAPI documentation: https://fastapi.tiangolo.com
- Review Angular documentation: https://angular.io

## 🎯 Key Features

✅ Local LLM integration with Ollama
✅ Model Context Protocol (MCP) for tool orchestration
✅ MongoDB and MySQL database operations
✅ Real-time chat interface
✅ Automatic tool discovery and execution
✅ Async operations for better performance
✅ Docker-based database setup
✅ RESTful API with automatic documentation
✅ Type-safe TypeScript frontend
✅ Responsive UI design

---

**Happy Coding! 🚀**
