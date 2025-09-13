"""
MCP Tool Registry for dynamic tool management.
"""

from typing import Any, Dict, List, Optional

from .base_tool import MCPBaseTool, MCPToolResult
from app.schemas.mcp.document import MCPTurn


class MCPToolRegistry:
    """
    Registry for managing MCP-compliant tools.
    
    Provides centralized tool registration, discovery, and execution
    following the Model Context Protocol patterns.
    """
    
    def __init__(self):
        self._tools: Dict[str, MCPBaseTool] = {}
    
    def register(self, name: str, tool: MCPBaseTool) -> None:
        """
        Register a tool in the registry.
        
        Args:
            name: Unique tool name
            tool: MCPBaseTool implementation
        """
        self._tools[name] = tool
    
    def unregister(self, name: str) -> bool:
        """
        Unregister a tool from the registry.
        
        Args:
            name: Tool name to remove
            
        Returns:
            bool: True if tool was removed, False if not found
        """
        return self._tools.pop(name, None) is not None
    
    def get_tool(self, name: str) -> Optional[MCPBaseTool]:
        """
        Get a tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            MCPBaseTool or None if not found
        """
        return self._tools.get(name)
    
    def list_tools(self) -> List[str]:
        """
        Get list of all registered tool names.
        
        Returns:
            List of tool names
        """
        return list(self._tools.keys())
    
    def execute_from_turn(self, turn: MCPTurn) -> MCPTurn:
        """
        Execute a tool from an MCP tool_code turn and return tool_output turn.
        
        Args:
            turn: MCP turn with role='tool_code'
            
        Returns:
            MCPTurn: tool_output turn with execution result
            
        Raises:
            ValueError: If turn is invalid or tool not found
        """
        if turn.role != "tool_code":
            raise ValueError(f"Expected tool_code turn, got {turn.role}")
        
        if not turn.tool_name:
            raise ValueError("tool_code turn missing tool_name")
        
        tool = self.get_tool(turn.tool_name)
        if not tool:
            # Return error turn instead of raising exception
            error_result = MCPToolResult(
                content=f"Error: Tool '{turn.tool_name}' not found in registry",
                success=False,
                error_message=f"Unknown tool: {turn.tool_name}"
            )
            return error_result.to_mcp_turn(turn.tool_name, turn.agent_id)
        
        # Execute the tool
        result = tool.from_mcp_turn(turn)
        return result.to_mcp_turn(turn.tool_name, turn.agent_id)
    
    def get_tools_schema(self) -> List[Dict[str, Any]]:
        """
        Get JSON schemas for all registered tools.
        
        Returns:
            List of tool schemas suitable for AI model context
        """
        return [tool.get_schema() for tool in self._tools.values()]
    
    def validate_tool_permissions(self, tool_names: List[str], allowed_tools: List[str]) -> bool:
        """
        Validate that requested tools are in the allowed list.
        
        Args:
            tool_names: List of tool names to validate
            allowed_tools: List of permitted tool names
            
        Returns:
            bool: True if all tools are allowed
        """
        return all(tool_name in allowed_tools for tool_name in tool_names)
    
    def filter_tools_by_permission(self, allowed_tools: List[str]) -> List[Dict[str, Any]]:
        """
        Get schemas for tools that are in the allowed list.
        
        Args:
            allowed_tools: List of permitted tool names
            
        Returns:
            List of schemas for allowed tools only
        """
        return [
            tool.get_schema() 
            for name, tool in self._tools.items() 
            if name in allowed_tools
        ]