"""
FastAPI Backend - Main Application
LLM Chat with MCP Tool Orchestration
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import httpx
import os
import logging
from typing import Optional, Dict, Any
import json

from app.models.schemas import (
    GenerateRequest,
    GenerateResponse,
    ToolCallRequest,
    ToolCallResponse,
    HealthResponse,
    ToolsListResponse,
    ToolSchema
)
from app.mcp.server import MCPRegistry, Tool
from app.mcp.tools.mongo_tool import (
    mongo_find,
    mongo_insert_one,
    mongo_insert_many,
    mongo_update_one,
    mongo_delete_one,
    mongo_count_documents,
    MONGO_TOOLS_SCHEMA
)
from app.mcp.tools.mysql_tool import (
    mysql_query_one,
    mysql_query_many,
    mysql_execute,
    mysql_execute_many,
    MYSQL_TOOLS_SCHEMA
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Environment configuration
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")

# Global MCP registry
mcp: Optional[MCPRegistry] = None


def register_mcp_tools() -> MCPRegistry:
    """Initialize and register all MCP tools."""
    registry = MCPRegistry()

    # Register MongoDB tools
    registry.register(Tool("mongo.find", mongo_find, MONGO_TOOLS_SCHEMA["mongo.find"]))
    registry.register(Tool("mongo.insert_one", mongo_insert_one, MONGO_TOOLS_SCHEMA["mongo.insert_one"]))
    registry.register(Tool("mongo.insert_many", mongo_insert_many, MONGO_TOOLS_SCHEMA["mongo.insert_many"]))
    registry.register(Tool("mongo.update_one", mongo_update_one, MONGO_TOOLS_SCHEMA["mongo.update_one"]))
    registry.register(Tool("mongo.delete_one", mongo_delete_one, MONGO_TOOLS_SCHEMA["mongo.delete_one"]))
    registry.register(Tool("mongo.count_documents", mongo_count_documents, MONGO_TOOLS_SCHEMA["mongo.count_documents"]))

    # Register MySQL tools
    registry.register(Tool("mysql.query_one", mysql_query_one, MYSQL_TOOLS_SCHEMA["mysql.query_one"]))
    registry.register(Tool("mysql.query_many", mysql_query_many, MYSQL_TOOLS_SCHEMA["mysql.query_many"]))
    registry.register(Tool("mysql.execute", mysql_execute, MYSQL_TOOLS_SCHEMA["mysql.execute"]))
    registry.register(Tool("mysql.execute_many", mysql_execute_many, MYSQL_TOOLS_SCHEMA["mysql.execute_many"]))

    logger.info(f"Registered {len(registry.list_tools())} MCP tools")
    return registry


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global mcp
    logger.info("Starting application...")

    # Initialize MCP registry
    mcp = register_mcp_tools()
    logger.info("MCP tools registered")

    yield

    logger.info("Shutting down application...")


# Create FastAPI app
app = FastAPI(
    title="LLM Chat with MCP",
    description="FastAPI backend for LLM interaction with MongoDB and MySQL via MCP",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    services = {}

    # Check Ollama
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            # Try to reach Ollama (some versions use /api/tags)
            ollama_base = OLLAMA_URL.rsplit('/', 1)[0]
            response = await client.get(f"{ollama_base}/api/tags")
            services["ollama"] = "ok" if response.status_code == 200 else "error"
    except Exception as e:
        services["ollama"] = f"error: {str(e)}"

    return {
        "status": "ok",
        "version": "1.0.0",
        "services": services
    }


@app.get("/mcp/tools", response_model=ToolsListResponse)
async def list_mcp_tools():
    """List all available MCP tools."""
    tools_schema = mcp.get_tools_schema()
    return {
        "tools": [
            ToolSchema(
                name=t["name"],
                description=t["description"],
                schema=t["schema"]
            )
            for t in tools_schema
        ],
        "count": len(tools_schema)
    }


@app.post("/mcp/call", response_model=ToolCallResponse)
async def mcp_call(payload: ToolCallRequest):
    """
    Execute an MCP tool.

    This endpoint allows direct invocation of registered MCP tools.
    """
    try:
        result = await mcp.call_tool(payload.tool, payload.params)
        return ToolCallResponse(result=result, error=None)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error executing tool {payload.tool}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {str(e)}")


def build_system_prompt() -> str:
    """Build system prompt with available tools."""
    tools_info = mcp.get_tools_schema()

    tools_description = "\n".join([
        f"- {tool['name']}: {tool['description']}"
        for tool in tools_info
    ])

    return f"""You are a helpful assistant with access to database tools.

Available tools:
{tools_description}

If you need to use a tool, respond with a JSON object in this format:
{{"action": "<tool_name>", "params": {{...}}}}

Otherwise, respond with plain text to answer the user's question.
"""


async def call_ollama(
    prompt: str,
    max_tokens: int = 256,
    temperature: float = 0.7,
    system_prompt: Optional[str] = None
) -> Dict[str, Any]:
    """
    Call Ollama LLM API.

    Args:
        prompt: User prompt
        max_tokens: Maximum tokens to generate
        temperature: Sampling temperature
        system_prompt: Optional system prompt

    Returns:
        Dictionary with LLM response
    """
    # Build the full prompt with system context if provided
    full_prompt = prompt
    if system_prompt:
        full_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nAssistant:"

    # Ollama API payload (adjust based on your Ollama version)
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "num_predict": max_tokens,
            "temperature": temperature
        }
    }

    logger.info(f"Calling Ollama with model: {OLLAMA_MODEL}")

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(OLLAMA_URL, json=payload)

            if response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail=f"Ollama error: {response.status_code} - {response.text}"
                )

            data = response.json()
            return data

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Ollama request timed out")
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Make sure it's running."
        )
    except Exception as e:
        logger.error(f"Ollama call failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"LLM error: {str(e)}")


def extract_text_from_ollama_response(data: Dict[str, Any]) -> str:
    """
    Extract generated text from Ollama response.
    Handles different response formats.
    """
    # Try different response formats
    if "response" in data:
        return data["response"]
    elif "text" in data:
        return data["text"]
    elif "choices" in data and len(data["choices"]) > 0:
        return data["choices"][0].get("text", "")
    else:
        logger.warning(f"Unknown Ollama response format: {data.keys()}")
        return str(data)


def parse_tool_call(text: str) -> Optional[Dict[str, Any]]:
    """
    Try to parse tool call from LLM response.

    Returns:
        Tool call dict if found, None otherwise
    """
    text = text.strip()

    # Check if response looks like JSON
    if text.startswith("{") and "action" in text:
        try:
            parsed = json.loads(text)
            if "action" in parsed and "params" in parsed:
                return parsed
        except json.JSONDecodeError:
            pass

    return None


@app.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest):
    """
    Generate text using LLM with optional tool calling.

    This endpoint:
    1. Sends the prompt to Ollama with tool descriptions
    2. Checks if LLM wants to call a tool
    3. If yes, executes the tool and returns result
    4. If no, returns the LLM's text response
    """
    # Build system prompt with available tools
    system_prompt = req.system_prompt or build_system_prompt()

    # Call Ollama
    ollama_response = await call_ollama(
        prompt=req.prompt,
        max_tokens=req.max_tokens,
        temperature=req.temperature,
        system_prompt=system_prompt
    )

    # Extract text from response
    text = extract_text_from_ollama_response(ollama_response)

    # Check if LLM is requesting a tool call
    tool_call = parse_tool_call(text)

    if tool_call:
        logger.info(f"LLM requested tool call: {tool_call['action']}")

        try:
            # Execute the tool
            tool_result = await mcp.call_tool(
                tool_call["action"],
                tool_call.get("params", {})
            )

            # Return both the tool call and result
            return GenerateResponse(
                text=f"Tool executed: {tool_call['action']}",
                metadata={
                    "ollama_response": ollama_response,
                    "tool_result": tool_result
                },
                tool_calls=[{
                    "tool": tool_call["action"],
                    "params": tool_call.get("params", {}),
                    "result": tool_result
                }]
            )
        except Exception as e:
            logger.error(f"Tool execution failed: {str(e)}")
            return GenerateResponse(
                text=f"Error executing tool: {str(e)}",
                metadata={"ollama_response": ollama_response, "error": str(e)},
                tool_calls=[{
                    "tool": tool_call["action"],
                    "params": tool_call.get("params", {}),
                    "error": str(e)
                }]
            )
    else:
        # Normal text response
        return GenerateResponse(
            text=text,
            metadata={"ollama_response": ollama_response}
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
