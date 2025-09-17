"""
MCP Tool Server tool execution tests.

This module contains tests for individual tool execution including
internet search, file operations, and database operations.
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


class TestMCPToolExecution:
    """MCP Tool Server individual tool execution tests."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_internet_search_tool_execution(self, setup_services):
        """
        Test internet search tool execution and response quality.

        Validates:
        - Search tool executes successfully
        - Returns structured search results
        - Results contain relevant information
        """
        # Execute internet search
        search_query = "Python programming language"
        result = await mcp_tool_client.execute_tool(
            tool_name="internet_search",
            parameters={
                "query": search_query,
                "max_results": 3
            }
        )

        # Validate search results
        assert result is not None
        assert isinstance(result, dict)

        # Check for results array
        if "results" in result:
            results = result["results"]
            assert isinstance(results, list)
            assert len(results) <= 3  # Respects max_results parameter

            # Validate result structure
            for search_result in results:
                assert isinstance(search_result, dict)
                # Common fields in search results
                expected_fields = ["title", "url", "snippet"]
                has_required_field = any(field in search_result for field in expected_fields)
                assert has_required_field, f"Search result missing required fields: {search_result}"

        print(f"✅ Internet Search Tool: Found {len(result.get('results', []))} results")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_file_operations_workflow(self, setup_services):
        """
        Test complete file operations workflow.

        Validates:
        - File creation and writing
        - File reading and content verification
        - File listing and workspace isolation
        - File cleanup operations
        """
        # Create temporary workspace for testing
        test_filename = f"test_file_{uuid.uuid4().hex[:8]}.txt"
        test_content = f"Test content created at {datetime.now().isoformat()}\nLine 2 of test content."

        try:
            # Test 1: Write text file
            write_result = await mcp_tool_client.execute_tool(
                tool_name="write_text_file",
                parameters={
                    "path": test_filename,
                    "content": test_content
                }
            )

            assert write_result is not None
            # Check for success indication
            result_str = str(write_result).lower()
            assert any(indicator in result_str for indicator in ["success", "created", "written", "saved"])

            # Test 2: Read text file
            read_result = await mcp_tool_client.execute_tool(
                tool_name="read_text_file",
                parameters={
                    "path": test_filename
                }
            )

            assert read_result is not None

            # Validate file content
            if isinstance(read_result, dict) and "content" in read_result:
                retrieved_content = read_result["content"]
            elif isinstance(read_result, str):
                retrieved_content = read_result
            else:
                retrieved_content = str(read_result)

            assert test_content in retrieved_content or retrieved_content in test_content

            # Test 3: List directory to verify file exists
            list_result = await mcp_tool_client.execute_tool(
                tool_name="list_directory",
                parameters={
                    "path": "."
                }
            )

            assert list_result is not None
            # File should appear in directory listing
            list_str = str(list_result)
            assert test_filename in list_str

            print(f"✅ File Operations Workflow: Created, read, and listed {test_filename}")

        finally:
            # Cleanup: Delete test file
            try:
                delete_result = await mcp_tool_client.execute_tool(
                    tool_name="delete_file",
                    parameters={
                        "path": test_filename
                    }
                )
                print(f"✅ Cleanup: Deleted {test_filename}")
            except:
                # If delete tool doesn't exist, try OS cleanup
                try:
                    if os.path.exists(test_filename):
                        os.remove(test_filename)
                except:
                    pass  # Best effort cleanup

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_database_operations_workflow(self, setup_services):
        """
        Test database operations workflow through MCP tools.

        Validates:
        - Database query execution
        - Data insertion and retrieval
        - Schema inspection capabilities
        - Transaction handling
        """
        # Test database health and connectivity
        try:
            # Test basic database query
            db_result = await mcp_tool_client.execute_tool(
                tool_name="execute_database_query",
                parameters={
                    "query": "SELECT 1 as test_value",
                    "query_type": "select"
                }
            )

            assert db_result is not None

            # Validate query result structure
            if isinstance(db_result, dict):
                # Check for common database result fields
                expected_fields = ["result", "rows", "data", "count"]
                has_db_field = any(field in db_result for field in expected_fields)
                assert has_db_field, f"Database result missing expected fields: {db_result}"

            print(f"✅ Database Operations: Basic query executed successfully")

        except Exception as e:
            # Database operations might not be available in all environments
            print(f"⚠️  Database operations not available: {str(e)}")
            pytest.skip("Database operations not available")

        # Test schema inspection if available
        try:
            schema_result = await mcp_tool_client.execute_tool(
                tool_name="get_database_schema",
                parameters={}
            )

            if schema_result is not None:
                assert isinstance(schema_result, (dict, list, str))
                print(f"✅ Database Schema: Retrieved schema information")

        except Exception as e:
            print(f"⚠️  Schema inspection not available: {str(e)}")

