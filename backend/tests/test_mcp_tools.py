"""
Unit tests for MCP tools library.

Tests the MCP-compliant tool wrappers following the Four Pillars architecture.
"""

import pytest
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

from app.libs.mcp_tools import (
    MCPBaseTool, 
    MCPToolResult, 
    write_text_file_mcp, 
    mcp_registry
)
from app.schemas.mcp.document import MCPTurn, MCPDocument


class TestMCPToolResult:
    """Test MCPToolResult functionality."""
    
    def test_successful_result_to_mcp_turn(self):
        """Test converting successful result to MCP turn."""
        result = MCPToolResult(
            content="Operation completed successfully",
            success=True,
            metadata={"file_path": "/tmp/test.txt"}
        )
        
        turn = result.to_mcp_turn("test_tool", "agent_123")
        
        assert turn.role == "tool_output"
        assert turn.content == "Operation completed successfully"
        assert turn.tool_name == "test_tool"
        assert turn.agent_id == "agent_123"
        assert turn.metadata["success"] is True
        assert turn.metadata["file_path"] == "/tmp/test.txt"
    
    def test_error_result_to_mcp_turn(self):
        """Test converting error result to MCP turn."""
        result = MCPToolResult(
            content="Operation failed",
            success=False,
            error_message="File not found"
        )
        
        turn = result.to_mcp_turn("test_tool")
        
        assert turn.role == "tool_output"
        assert turn.content == "Operation failed"
        assert turn.tool_name == "test_tool"
        assert turn.agent_id is None
        assert turn.metadata["success"] is False
        assert turn.metadata["error_message"] == "File not found"


class MockTool(MCPBaseTool):
    """Mock tool for testing base functionality."""
    
    def __init__(self):
        super().__init__("mock_tool", "A mock tool for testing")
        self.execute_called = False
        self.last_params = None
    
    def execute(self, params: Dict[str, Any]) -> MCPToolResult:
        self.execute_called = True
        self.last_params = params
        
        if params.get("should_fail"):
            raise ValueError("Mock failure")
        
        return MCPToolResult(
            content=f"Mock tool executed with params: {params}",
            success=True,
            metadata={"executed_at": datetime.utcnow().isoformat()}
        )


class TestMCPBaseTool:
    """Test MCPBaseTool base class functionality."""
    
    def test_from_mcp_turn_success(self):
        """Test executing tool from valid MCP turn."""
        tool = MockTool()
        
        turn = MCPTurn(
            role="tool_code",
            content="Execute mock tool",
            tool_name="mock_tool",
            tool_params={"test_param": "test_value"}
        )
        
        result = tool.from_mcp_turn(turn)
        
        assert tool.execute_called is True
        assert tool.last_params == {"test_param": "test_value"}
        assert result.success is True
        assert "Mock tool executed" in result.content
    
    def test_from_mcp_turn_tool_name_mismatch(self):
        """Test tool name validation."""
        tool = MockTool()
        
        turn = MCPTurn(
            role="tool_code",
            content="Execute wrong tool",
            tool_name="wrong_tool",
            tool_params={}
        )
        
        with pytest.raises(ValueError, match="Tool name mismatch"):
            tool.from_mcp_turn(turn)
    
    def test_from_mcp_turn_invalid_role(self):
        """Test role validation."""
        tool = MockTool()
        
        turn = MCPTurn(
            role="assistant",
            content="Not a tool turn",
            tool_name="mock_tool"
        )
        
        with pytest.raises(ValueError, match="Expected tool_code turn"):
            tool.from_mcp_turn(turn)
    
    def test_from_mcp_turn_execution_error(self):
        """Test error handling during tool execution."""
        tool = MockTool()
        
        turn = MCPTurn(
            role="tool_code",
            content="Execute failing tool",
            tool_name="mock_tool",
            tool_params={"should_fail": True}
        )
        
        result = tool.from_mcp_turn(turn)
        
        assert result.success is False
        assert "Tool execution failed" in result.content
        assert "Mock failure" in result.error_message
    
    def test_get_schema(self):
        """Test schema generation."""
        tool = MockTool()
        schema = tool.get_schema()
        
        assert schema["name"] == "mock_tool"
        assert schema["description"] == "A mock tool for testing"
        assert "parameters" in schema


class TestWriteTextFileTool:
    """Test write_text_file MCP tool."""
    
    def test_successful_file_write(self):
        """Test successful file writing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test.txt"
            content = "Hello, MCP world!"
            
            params = {
                "path": str(file_path),
                "content": content
            }
            
            result = write_text_file_mcp.execute(params)
            
            assert result.success is True
            assert "Success: The file" in result.content
            assert file_path.exists()
            assert file_path.read_text() == content
            assert result.metadata["content_length"] == len(content)
    
    def test_missing_path_parameter(self):
        """Test error when path parameter is missing."""
        params = {"content": "test content"}
        
        result = write_text_file_mcp.execute(params)
        
        assert result.success is False
        assert "'path' parameter is required" in result.content
        assert "Missing required parameter: path" in result.error_message
    
    def test_missing_content_parameter(self):
        """Test error when content parameter is missing."""
        params = {"path": "/tmp/test.txt"}
        
        result = write_text_file_mcp.execute(params)
        
        assert result.success is False
        assert "'content' parameter is required" in result.content
        assert "Missing required parameter: content" in result.error_message
    
    def test_security_validation_disallowed_path(self):
        """Test security validation for disallowed paths."""
        params = {
            "path": "/etc/passwd",  # Should be disallowed
            "content": "malicious content"
        }
        
        result = write_text_file_mcp.execute(params)
        
        assert result.success is False
        assert "not within allowed directories" in result.content
        assert "Path security violation" in result.error_message
    
    def test_create_parent_directories(self):
        """Test that parent directories are created."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "nested" / "dirs" / "test.txt"
            content = "nested file content"
            
            params = {
                "path": str(file_path),
                "content": content
            }
            
            result = write_text_file_mcp.execute(params)
            
            assert result.success is True
            assert file_path.exists()
            assert file_path.read_text() == content
    
    def test_from_mcp_turn_integration(self):
        """Test full MCP turn integration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "mcp_test.txt"
            
            turn = MCPTurn(
                role="tool_code",
                content="Write test file",
                tool_name="write_text_file",
                tool_params={
                    "path": str(file_path),
                    "content": "MCP integration test"
                },
                agent_id="test_agent"
            )
            
            result = write_text_file_mcp.from_mcp_turn(turn)
            
            assert result.success is True
            assert file_path.exists()
            assert file_path.read_text() == "MCP integration test"
    
    def test_get_schema(self):
        """Test tool schema generation."""
        schema = write_text_file_mcp.get_schema()
        
        assert schema["name"] == "write_text_file"
        assert "parameters" in schema
        assert "path" in schema["parameters"]["properties"]
        assert "content" in schema["parameters"]["properties"]
        assert schema["parameters"]["required"] == ["path", "content"]


class TestMCPToolRegistry:
    """Test MCP tool registry functionality."""
    
    def test_register_and_get_tool(self):
        """Test tool registration and retrieval."""
        registry = mcp_registry
        initial_count = len(registry.list_tools())
        
        mock_tool = MockTool()
        registry.register("test_mock", mock_tool)
        
        retrieved_tool = registry.get_tool("test_mock")
        assert retrieved_tool is mock_tool
        assert len(registry.list_tools()) == initial_count + 1
        
        # Clean up
        registry.unregister("test_mock")
    
    def test_unregister_tool(self):
        """Test tool unregistration."""
        registry = mcp_registry
        
        mock_tool = MockTool()
        registry.register("temp_tool", mock_tool)
        
        assert registry.get_tool("temp_tool") is not None
        
        success = registry.unregister("temp_tool")
        assert success is True
        assert registry.get_tool("temp_tool") is None
        
        # Unregistering non-existent tool returns False
        success = registry.unregister("non_existent")
        assert success is False
    
    def test_execute_from_turn(self):
        """Test executing tool from MCP turn via registry."""
        registry = mcp_registry
        
        mock_tool = MockTool()
        registry.register("mock_tool", mock_tool)  # Use the tool's actual name
        
        try:
            turn = MCPTurn(
                role="tool_code",
                content="Execute via registry",
                tool_name="mock_tool",  # Match the tool's name
                tool_params={"test": "value"},
                agent_id="test_agent"
            )
            
            result_turn = registry.execute_from_turn(turn)
            
            assert result_turn.role == "tool_output"
            assert result_turn.tool_name == "mock_tool"
            assert result_turn.agent_id == "test_agent"
            assert result_turn.metadata["success"] is True
            
        finally:
            registry.unregister("mock_tool")
    
    def test_execute_unknown_tool(self):
        """Test executing unknown tool returns error turn."""
        registry = mcp_registry
        
        turn = MCPTurn(
            role="tool_code",
            content="Execute unknown tool",
            tool_name="unknown_tool",
            tool_params={}
        )
        
        result_turn = registry.execute_from_turn(turn)
        
        assert result_turn.role == "tool_output"
        assert result_turn.tool_name == "unknown_tool"
        assert result_turn.metadata["success"] is False
        assert "not found in registry" in result_turn.content
    
    def test_get_tools_schema(self):
        """Test getting schemas for all registered tools."""
        registry = mcp_registry
        schemas = registry.get_tools_schema()
        
        # Should at least have the write_text_file tool
        assert len(schemas) >= 1
        
        write_tool_schema = next(
            (schema for schema in schemas if schema["name"] == "write_text_file"),
            None
        )
        assert write_tool_schema is not None
    
    def test_validate_tool_permissions(self):
        """Test tool permission validation."""
        registry = mcp_registry
        
        # Valid permissions
        assert registry.validate_tool_permissions(
            ["write_text_file"], 
            ["write_text_file", "other_tool"]
        ) is True
        
        # Invalid permissions
        assert registry.validate_tool_permissions(
            ["disallowed_tool"],
            ["write_text_file"]
        ) is False
    
    def test_filter_tools_by_permission(self):
        """Test filtering tools by permission."""
        registry = mcp_registry
        
        # Mock tool for testing
        mock_tool = MockTool()
        registry.register("permission_test", mock_tool)
        
        try:
            allowed_schemas = registry.filter_tools_by_permission(["write_text_file"])
            schema_names = [schema["name"] for schema in allowed_schemas]
            
            assert "write_text_file" in schema_names
            assert "permission_test" not in schema_names
            
        finally:
            registry.unregister("permission_test")


class TestWebSearchTool:
    """Test WebSearchTool functionality."""
    
    def test_successful_web_search(self):
        """Test successful web search execution."""
        from app.libs.mcp_tools.web_search import WebSearchTool
        
        tool = WebSearchTool()
        
        params = {
            "query": "AI agent architecture patterns",
            "max_results": 5
        }
        
        result = tool.execute(params)
        
        assert result.success is True
        assert "AI agent architecture patterns" in result.content
        assert "search_requested" in result.content
        assert result.metadata["query"] == "AI agent architecture patterns"
        assert "search_timestamp" in result.metadata
    
    def test_missing_query_parameter(self):
        """Test web search with missing query parameter."""
        from app.libs.mcp_tools.web_search import WebSearchTool
        
        tool = WebSearchTool()
        result = tool.execute({})
        
        assert result.success is False
        assert "query' parameter is required" in result.content
        assert "Missing required parameter: query" in result.error_message
    
    def test_empty_query_parameter(self):
        """Test web search with empty query parameter."""
        from app.libs.mcp_tools.web_search import WebSearchTool
        
        tool = WebSearchTool()
        result = tool.execute({"query": ""})
        
        assert result.success is False
        assert "Search query cannot be empty" in result.content
        assert "Empty search query" in result.error_message
    
    def test_from_mcp_turn_integration(self):
        """Test web search tool integration with MCP turn."""
        from app.libs.mcp_tools.web_search import WebSearchTool
        
        tool = WebSearchTool()
        
        turn = MCPTurn(
            role="tool_code",
            content="Searching for information",
            tool_name="web_search",
            tool_params={"query": "machine learning trends"},
            agent_id="test_agent"
        )
        
        result = tool.from_mcp_turn(turn)
        
        assert result.success is True
        assert "machine learning trends" in result.content
        assert result.metadata["query"] == "machine learning trends"
    
    def test_get_schema(self):
        """Test web search tool schema."""
        from app.libs.mcp_tools.web_search import WebSearchTool
        
        tool = WebSearchTool()
        schema = tool.get_schema()
        
        assert schema["name"] == "web_search"
        assert "web search" in schema["description"].lower()
        assert "query" in schema["parameters"]["properties"]
        assert "max_results" in schema["parameters"]["properties"]
        assert schema["parameters"]["required"] == ["query"]
    
    def test_web_search_tool_registry_integration(self):
        """Test that web search tool is properly registered."""
        registry = mcp_registry
        
        # Check that web_search is registered
        tool = registry.get_tool("web_search")
        assert tool is not None
        assert tool.tool_name == "web_search"
        
        # Check that it's in the tools list
        tools = registry.list_tools()
        assert "web_search" in tools
        
        # Check that it's in schemas
        schemas = registry.get_tools_schema()
        web_search_schema = next(
            (schema for schema in schemas if schema["name"] == "web_search"),
            None
        )
        assert web_search_schema is not None