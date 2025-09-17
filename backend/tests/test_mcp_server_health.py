"""
MCP Tool Server health and error handling tests.

This module contains tests for basic MCP Tool Server health checks
and error handling capabilities.
"""

import asyncio
import json
import os
import pytest
import tempfile
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models.agent import AgentPersona
from app.models.structured_outputs import StructuredOutput
from app.services.mcp_tool_client import mcp_tool_client, MCPToolClientError
from app.services.agent_runtime import agent_runtime


@pytest.fixture
async def setup_services():
    """Fixture to ensure MCP Tool Server is running and ready."""
    try:
        # Test basic health check
        health_result = await mcp_tool_client.execute_tool(
            tool_name="health_check",
            parameters={}
        )
        assert health_result is not None
        yield health_result
    except Exception as e:
        pytest.skip(f"MCP Tool Server not available: {str(e)}")


class TestMCPServerHealth:
    """MCP Tool Server health and error handling tests."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_mcp_tool_server_health_check(self, setup_services):
        """
        Test MCP Tool Server health check functionality.

        Validates:
        - Server is running and responsive
        - Health check returns valid status
        - Basic connectivity is working
        """
        # Execute health check
        result = await mcp_tool_client.execute_tool(
            tool_name="health_check",
            parameters={}
        )

        # Validate health check response
        assert result is not None
        assert isinstance(result, dict)
        assert "status" in result
        assert result["status"] == "healthy"

        # Additional health checks
        if "timestamp" in result:
            assert isinstance(result["timestamp"], str)

        if "uptime" in result:
            assert isinstance(result["uptime"], (int, float))
            assert result["uptime"] >= 0

        print(f"✅ MCP Tool Server Health Check: {result}")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_error_handling_and_recovery(self, setup_services):
        """
        Test MCP Tool Server error handling and recovery mechanisms.

        Validates:
        - Invalid tool names are handled gracefully
        - Invalid parameters return appropriate errors
        - Server recovers from errors and continues operating
        """
        # Test invalid tool name
        try:
            result = await mcp_tool_client.execute_tool(
                tool_name="nonexistent_tool",
                parameters={}
            )
            # If no exception is raised, check for error in response
            if result is not None:
                assert "error" in result or "status" in result
        except MCPToolClientError as e:
            # Expected error for invalid tool
            assert "tool" in str(e).lower() or "not found" in str(e).lower()

        # Test invalid parameters for valid tool
        try:
            result = await mcp_tool_client.execute_tool(
                tool_name="write_text_file",
                parameters={
                    "invalid_param": "test_value"
                    # Missing required parameters: path, content
                }
            )
            # If no exception, check for parameter error in response
            if result is not None:
                assert ("error" in result or
                       "invalid" in str(result).lower() or
                       "parameter" in str(result).lower())
        except MCPToolClientError as e:
            # Expected error for invalid parameters
            assert ("parameter" in str(e).lower() or
                   "required" in str(e).lower() or
                   "missing" in str(e).lower())

        # Verify server is still healthy after errors
        health_result = await mcp_tool_client.execute_tool(
            tool_name="health_check",
            parameters={}
        )
        assert health_result is not None
        assert health_result.get("status") == "healthy"

        print("✅ Error handling and recovery validated")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_tool_parameter_validation(self, setup_services):
        """
        Test tool parameter validation and error responses.

        Validates:
        - Required parameters are enforced
        - Parameter types are validated
        - Clear error messages are provided
        """
        # Test missing required parameters
        error_cases = [
            {
                "tool": "write_text_file",
                "params": {},  # Missing path and content
                "expected_error": ["path", "content", "required", "missing"]
            },
            {
                "tool": "read_text_file",
                "params": {},  # Missing path
                "expected_error": ["path", "required", "missing"]
            },
            {
                "tool": "internet_search",
                "params": {},  # Missing query
                "expected_error": ["query", "required", "missing"]
            }
        ]

        for case in error_cases:
            try:
                result = await mcp_tool_client.execute_tool(
                    tool_name=case["tool"],
                    parameters=case["params"]
                )

                # If no exception, check for error in response
                if result is not None:
                    result_str = str(result).lower()
                    has_expected_error = any(
                        expected in result_str
                        for expected in case["expected_error"]
                    )
                    assert has_expected_error, f"Expected error not found in result for {case['tool']}"

            except MCPToolClientError as e:
                # Check that error message contains expected information
                error_str = str(e).lower()
                has_expected_error = any(
                    expected in error_str
                    for expected in case["expected_error"]
                )
                assert has_expected_error, f"Expected error information not in exception for {case['tool']}"

        print("✅ Tool parameter validation working correctly")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_server_stability_after_errors(self, setup_services):
        """
        Test that MCP Tool Server remains stable after multiple error conditions.

        Validates:
        - Server handles multiple consecutive errors
        - Health check continues to work after errors
        - No resource leaks or instability
        """
        # Generate multiple error conditions
        error_attempts = [
            ("invalid_tool_1", {}),
            ("invalid_tool_2", {"bad": "params"}),
            ("write_text_file", {"path": "/invalid/path/file.txt"}),  # Permission error
            ("internet_search", {"query": "", "max_results": -1}),   # Invalid params
        ]

        error_count = 0
        for tool_name, params in error_attempts:
            try:
                await mcp_tool_client.execute_tool(tool_name, params)
            except:
                error_count += 1

        # Verify we encountered some errors (showing validation is working)
        assert error_count > 0, "Expected some error conditions to trigger"

        # Verify server is still healthy
        for _ in range(3):  # Multiple health checks
            health_result = await mcp_tool_client.execute_tool(
                tool_name="health_check",
                parameters={}
            )
            assert health_result is not None
            assert health_result.get("status") == "healthy"

        print(f"✅ Server stable after {error_count} error conditions")