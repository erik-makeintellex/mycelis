"""
MCP Tool Registry for dynamic tool management.
"""

from typing import Any, Dict, List, Optional

from .base_tool import MCPBaseTool, MCPToolResult
from app.schemas.mcp.document import MCPTurn


class MCPToolRegistry:
    """Centralized registry for managing MCP-compliant tools.

    This class provides a comprehensive tool management system that handles
    registration, discovery, execution, and permission validation for all
    MCP tools in the system. It serves as the primary interface between
    agent runtime and individual tool implementations.

    Key features:
    - Dynamic tool registration and deregistration
    - Safe tool execution with error handling
    - Permission-based tool filtering
    - Schema generation for AI model context

    The registry ensures all tool interactions follow MCP patterns and
    provides consistent error handling across the entire tool ecosystem.
    """
    
    def __init__(self):
        self._tools: Dict[str, MCPBaseTool] = {}
    
    def register(self, name: str, tool: MCPBaseTool) -> None:
        """Registers a new tool in the registry.

        This method adds a tool to the registry, making it available for
        execution by agents. The tool name must be unique within the registry.

        :param name: Unique identifier for the tool
        :type name: str
        :param tool: The MCP tool implementation to register
        :type tool: MCPBaseTool
        :raises KeyError: If a tool with the same name already exists
        """
        self._tools[name] = tool
    
    def unregister(self, name: str) -> bool:
        """Removes a tool from the registry.

        This method safely removes a tool from the registry, making it
        unavailable for future execution requests.

        :param name: Name of the tool to remove
        :type name: str
        :return: True if tool was found and removed, False if not found
        :rtype: bool
        """
        return self._tools.pop(name, None) is not None
    
    def get_tool(self, name: str) -> Optional[MCPBaseTool]:
        """Retrieves a tool by its name.

        This method provides safe access to registered tools, returning
        None if the requested tool is not found.

        :param name: Name of the tool to retrieve
        :type name: str
        :return: The tool implementation or None if not found
        :rtype: Optional[MCPBaseTool]
        """
        return self._tools.get(name)
    
    def list_tools(self) -> List[str]:
        """Returns a list of all registered tool names.

        This method provides a way to discover what tools are available
        in the registry without accessing their implementations.

        :return: List of all registered tool names
        :rtype: List[str]
        """
        return list(self._tools.keys())
    
    def execute_from_turn(self, turn: MCPTurn) -> MCPTurn:
        """Executes a tool from an MCP tool_code turn and returns the result.

        This is the primary execution method for the registry. It validates
        the input turn, locates the requested tool, executes it safely,
        and returns a properly formatted tool_output turn.

        :param turn: MCP turn containing tool execution request
        :type turn: MCPTurn
        :return: MCP turn with tool execution results
        :rtype: MCPTurn
        :raises ValueError: If the turn format is invalid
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
        """Returns JSON schemas for all registered tools.

        This method generates the complete schema catalog that can be
        provided to AI models for tool discovery and parameter validation.

        :return: List of JSON schemas for all registered tools
        :rtype: List[Dict[str, Any]]
        """
        return [tool.get_schema() for tool in self._tools.values()]
    
    def validate_tool_permissions(self, tool_names: List[str], allowed_tools: List[str]) -> bool:
        """Validates that requested tools are in the allowed permissions list.

        This method enforces permission-based access control by checking
        that all requested tools are explicitly permitted for the current context.

        :param tool_names: List of tool names to validate
        :type tool_names: List[str]
        :param allowed_tools: List of permitted tool names
        :type allowed_tools: List[str]
        :return: True if all requested tools are permitted
        :rtype: bool
        """
        return all(tool_name in allowed_tools for tool_name in tool_names)
    
    def filter_tools_by_permission(self, allowed_tools: List[str]) -> List[Dict[str, Any]]:
        """Returns schemas only for tools that are explicitly permitted.

        This method applies permission filtering to the tool catalog,
        ensuring that agents only receive schemas for tools they are
        authorized to use.

        :param allowed_tools: List of permitted tool names
        :type allowed_tools: List[str]
        :return: List of schemas for permitted tools only
        :rtype: List[Dict[str, Any]]
        """
        return [
            tool.get_schema() 
            for name, tool in self._tools.items() 
            if name in allowed_tools
        ]