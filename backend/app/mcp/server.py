"""
MCP (Model Context Protocol) Server - Tool Registry and Dispatcher
"""
from typing import Dict, Any, Callable, Optional, List
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class Tool:
    """Represents a tool that can be called by the LLM or user."""
    name: str
    fn: Callable[..., Any]
    schema: Dict[str, Any]
    description: str = ""

    def __post_init__(self):
        if not self.description and self.schema:
            self.description = self.schema.get("description", "")


class MCPRegistry:
    """
    Registry for MCP tools.
    Manages registration, listing, and execution of tools.
    """

    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        logger.info("MCP Registry initialized")

    def register(self, tool: Tool) -> None:
        """Register a new tool in the registry."""
        self.tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")

    def list_tools(self) -> List[str]:
        """Return list of all registered tool names."""
        return list(self.tools.keys())

    def get_tools_schema(self) -> List[Dict[str, Any]]:
        """Return detailed schema for all tools."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "schema": tool.schema
            }
            for tool in self.tools.values()
        ]

    async def call_tool(self, name: str, params: Dict[str, Any]) -> Any:
        """
        Execute a tool by name with given parameters.

        Args:
            name: Tool name
            params: Dictionary of parameters for the tool

        Returns:
            Result from the tool execution

        Raises:
            KeyError: If tool not found
            Exception: If tool execution fails
        """
        if name not in self.tools:
            available = ", ".join(self.list_tools())
            raise KeyError(
                f"Tool '{name}' not found. Available tools: {available}"
            )

        tool = self.tools[name]
        logger.info(f"Calling tool '{name}' with params: {params}")

        try:
            result = await tool.fn(**params)
            logger.info(f"Tool '{name}' executed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool '{name}' execution failed: {str(e)}")
            raise
