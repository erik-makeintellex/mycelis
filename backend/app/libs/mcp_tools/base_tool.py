"""
Base classes for MCP-compliant tools.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import uuid4

from pydantic import BaseModel

from app.schemas.mcp.document import MCPTurn


class MCPToolResult(BaseModel):
    """Result from MCP tool execution.

    This class encapsulates the output from an MCP tool execution, providing
    structured data that can be easily converted into an MCP tool_output turn.
    It includes both the primary content and metadata about the execution.

    :param content: The primary output content from the tool execution
    :type content: str
    :param success: Whether the tool execution was successful
    :type success: bool
    :param error_message: Error message if execution failed, None if successful
    :type error_message: Optional[str]
    :param metadata: Additional structured data about the execution
    :type metadata: Dict[str, Any]
    """
    
    content: str
    success: bool = True
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = {}
    
    def to_mcp_turn(self, tool_name: str, agent_id: Optional[str] = None) -> MCPTurn:
        """Converts this tool result into a properly formatted MCP tool_output turn.

        This method transforms the tool execution result into an MCP turn that can
        be appended to an MCP document, maintaining the proper structure for
        agent communication and audit trails.

        :param tool_name: Name of the tool that produced this result
        :type tool_name: str
        :param agent_id: Optional identifier of the agent that executed the tool
        :type agent_id: Optional[str]
        :return: An MCP turn with role='tool_output' containing this result
        :rtype: MCPTurn
        """
        return MCPTurn(
            role="tool_output",
            content=self.content,
            tool_name=tool_name,
            agent_id=agent_id,
            metadata={
                "success": self.success,
                "error_message": self.error_message,
                **self.metadata
            }
        )


class MCPBaseTool(ABC):
    """Abstract base class for all MCP-compliant tools.

    This class defines the interface that all tools must implement to be
    compatible with the Model Context Protocol. It ensures consistent
    behavior across all tools in the system, providing a standardized
    way to execute tools and convert results to MCP turns.

    All concrete tool implementations must inherit from this class and
    implement the execute method.

    :param tool_name: Unique identifier for this tool
    :type tool_name: str
    :param description: Human-readable description of what this tool does
    :type description: str
    """
    
    def __init__(self, tool_name: str, description: str):
        self.tool_name = tool_name
        self.description = description
    
    @abstractmethod
    def execute(self, params: Dict[str, Any]) -> MCPToolResult:
        """Executes the tool with the provided parameters.

        This is the core method that all MCP tools must implement. It receives
        the tool parameters extracted from an MCP tool_code turn and performs
        the actual tool operation, returning a structured result.

        :param params: Dictionary containing the tool parameters from MCP context
        :type params: Dict[str, Any]
        :return: Structured result containing output and execution metadata
        :rtype: MCPToolResult
        :raises Exception: May raise various exceptions depending on tool operation
        """
        pass
    
    def from_mcp_turn(self, turn: MCPTurn) -> MCPToolResult:
        """Executes the tool directly from an MCP tool_code turn.

        This method provides a convenient interface for executing a tool
        directly from an MCP turn without manually extracting parameters.
        It validates the turn structure and delegates to the execute method.

        :param turn: MCP turn containing tool execution request
        :type turn: MCPTurn
        :return: Structured result from tool execution
        :rtype: MCPToolResult
        :raises ValueError: If the turn is not a tool_code turn or tool name mismatch
        :raises Exception: Any exception from the underlying tool execution
        """
        if turn.role != "tool_code":
            raise ValueError(f"Expected tool_code turn, got {turn.role}")
        
        if turn.tool_name != self.tool_name:
            raise ValueError(f"Tool name mismatch: expected {self.tool_name}, got {turn.tool_name}")
        
        params = turn.tool_params or {}
        
        try:
            return self.execute(params)
        except Exception as e:
            return MCPToolResult(
                content=f"Tool execution failed: {str(e)}",
                success=False,
                error_message=str(e)
            )
    
    def get_schema(self) -> Dict[str, Any]:
        """Returns the JSON schema definition for this tool's parameters.

        This method provides the parameter schema used by agents and UIs
        to understand what parameters this tool accepts. The schema follows
        JSON Schema specification and is used for validation and UI generation.

        :return: JSON Schema definition for tool parameters
        :rtype: Dict[str, Any]
        """
        return {
            "name": self.tool_name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }