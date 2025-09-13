"""
File system tools for MCP-compliant agent interactions.
"""

import os
from pathlib import Path
from typing import Any, Dict

from .base_tool import MCPBaseTool, MCPToolResult


class WriteTextFileTool(MCPBaseTool):
    """
    MCP-compliant tool for writing text files.
    
    This tool writes or overwrites text files at specified paths,
    following the MCP pattern of consuming tool_code turns and
    producing tool_output turns.
    """
    
    def __init__(self):
        super().__init__(
            tool_name="write_text_file",
            description="Writes or overwrites a text file at a specified path"
        )
        
        # Define allowed base directories for security
        self.allowed_dirs = [
            "/home/erik/MakeIntellex/Projects/mycelis",
            "/tmp",
            "/var/tmp"
        ]
    
    def execute(self, params: Dict[str, Any]) -> MCPToolResult:
        """
        Execute file writing with MCP compliance.
        
        Args:
            params: Dict containing 'path' and 'content' keys
            
        Returns:
            MCPToolResult: Success/failure result with human-readable message
        """
        try:
            # Validate required parameters
            if "path" not in params:
                return MCPToolResult(
                    content="Error: 'path' parameter is required",
                    success=False,
                    error_message="Missing required parameter: path"
                )
            
            if "content" not in params:
                return MCPToolResult(
                    content="Error: 'content' parameter is required",
                    success=False,
                    error_message="Missing required parameter: content"
                )
            
            file_path = str(params["path"])
            content = str(params["content"])
            
            # Security validation - ensure path is within allowed directories
            abs_path = Path(file_path).resolve()
            allowed = any(
                str(abs_path).startswith(allowed_dir) 
                for allowed_dir in self.allowed_dirs
            )
            
            if not allowed:
                return MCPToolResult(
                    content=f"Error: Path '{file_path}' is not within allowed directories",
                    success=False,
                    error_message="Path security violation"
                )
            
            # Create parent directories if they don't exist
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write the file
            abs_path.write_text(content, encoding="utf-8")
            
            # Return success result
            return MCPToolResult(
                content=f"Success: The file '{file_path}' was saved successfully.",
                success=True,
                metadata={
                    "file_path": str(abs_path),
                    "content_length": len(content),
                    "encoding": "utf-8"
                }
            )
            
        except PermissionError:
            return MCPToolResult(
                content=f"Error: Permission denied for path '{file_path}'",
                success=False,
                error_message="Permission denied"
            )
        except OSError as e:
            return MCPToolResult(
                content=f"Error: Failed to write file '{file_path}': {str(e)}",
                success=False,
                error_message=f"OS error: {str(e)}"
            )
        except Exception as e:
            return MCPToolResult(
                content=f"Error: An unexpected error occurred: {str(e)}",
                success=False,
                error_message=f"Unexpected error: {str(e)}"
            )
    
    def get_schema(self) -> Dict[str, Any]:
        """Get JSON schema for write_text_file parameters."""
        return {
            "name": self.tool_name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "The absolute path where the file should be saved, including filename and extension"
                    },
                    "content": {
                        "type": "string",
                        "description": "The text content to write into the file"
                    }
                },
                "required": ["path", "content"]
            }
        }


# Create the tool instance for export
write_text_file_mcp = WriteTextFileTool()