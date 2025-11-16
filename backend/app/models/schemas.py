"""
Pydantic models for API request/response schemas
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List


class GenerateRequest(BaseModel):
    """Request model for LLM generation endpoint."""
    prompt: str = Field(..., description="User prompt for the LLM")
    max_tokens: int = Field(default=256, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, description="Sampling temperature")
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional system prompt"
    )


class GenerateResponse(BaseModel):
    """Response model for LLM generation endpoint."""
    text: str = Field(..., description="Generated text from LLM")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata from LLM"
    )
    tool_calls: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Any tool calls requested by the LLM"
    )


class ToolCallRequest(BaseModel):
    """Request model for MCP tool execution."""
    tool: str = Field(..., description="Tool name to execute")
    params: Dict[str, Any] = Field(
        default_factory=dict,
        description="Parameters for the tool"
    )


class ToolCallResponse(BaseModel):
    """Response model for MCP tool execution."""
    result: Any = Field(..., description="Result from tool execution")
    error: Optional[str] = Field(default=None, description="Error message if failed")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = Field(..., description="Service status")
    version: str = Field(default="1.0.0", description="API version")
    services: Dict[str, str] = Field(
        default_factory=dict,
        description="Status of dependent services"
    )


class ToolSchema(BaseModel):
    """Schema for a single tool."""
    name: str
    description: str
    schema: Dict[str, Any]


class ToolsListResponse(BaseModel):
    """Response model listing available tools."""
    tools: List[ToolSchema]
    count: int
