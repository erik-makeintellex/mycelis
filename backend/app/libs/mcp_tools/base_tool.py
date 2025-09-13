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
    """
    Result from MCP tool execution.
    
    Contains the output content and metadata for creating
    a tool_output MCP turn.
    """
    
    content: str
    success: bool = True
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = {}
    
    def to_mcp_turn(self, tool_name: str, agent_id: Optional[str] = None) -> MCPTurn:
        """Convert result to MCP tool_output turn."""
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
    """
    Abstract base class for MCP-compliant tools.
    
    All tools must implement the execute method that takes
    tool parameters and returns an MCPToolResult.
    """
    
    def __init__(self, tool_name: str, description: str):
        self.tool_name = tool_name
        self.description = description
    
    @abstractmethod
    def execute(self, params: Dict[str, Any]) -> MCPToolResult:
        """
        Execute the tool with given parameters.
        
        Args:
            params: Tool parameters from MCP tool_code turn
            
        Returns:
            MCPToolResult: Result containing output content
        """
        pass
    
    def from_mcp_turn(self, turn: MCPTurn) -> MCPToolResult:
        """
        Execute tool from MCP tool_code turn.
        
        Args:
            turn: MCP turn with role='tool_code'
            
        Returns:
            MCPToolResult: Result for creating tool_output turn
            
        Raises:
            ValueError: If turn is not a tool_code turn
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
        """
        Get JSON schema for this tool's parameters.
        
        Returns:
            Dict containing the JSON schema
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