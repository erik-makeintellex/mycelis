"""
MCP Tools Library - MCP-compliant tool wrappers for agent interactions.

This library provides tool wrappers that consume MCP turns (tool_code)
and produce MCP turns (tool_output) following the Model Context Protocol.
"""

from .base_tool import MCPBaseTool, MCPToolResult
from .file_system import write_text_file_mcp
from .web_search import web_search_mcp
from .registry import MCPToolRegistry

# Global tool registry
mcp_registry = MCPToolRegistry()

# Register built-in tools
mcp_registry.register("write_text_file", write_text_file_mcp)
mcp_registry.register("web_search", web_search_mcp)

__all__ = [
    "MCPBaseTool",
    "MCPToolResult", 
    "write_text_file_mcp",
    "web_search_mcp",
    "MCPToolRegistry",
    "mcp_registry"
]