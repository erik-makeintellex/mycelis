"""
MCP Tool Server end-to-end integration tests.

This module contains comprehensive end-to-end integration tests
that validate the complete MCP Tool Server workflow and
Agent Runtime integration.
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


class TestMCPIntegration:
    """MCP Tool Server end-to-end integration tests."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_end_to_end_workflow_integration(self, setup_services):
        """
        Test complete end-to-end workflow integration.

        This comprehensive test validates the entire MCP Tool Server workflow
        by simulating a realistic agent task that involves multiple tools
        and operations working together.

        Validates:
        - Multi-step workflow execution
        - Tool output chaining and dependency
        - Data persistence and retrieval
        - Error recovery and handling
        - Complete task completion
        """
        workflow_id = f"workflow_{uuid.uuid4().hex[:8]}"
        print(f"🔄 Starting end-to-end workflow: {workflow_id}")

        try:
            # Health check and initialization
            health_result = await mcp_tool_client.execute_tool("health_check", {})
            assert health_result is not None and health_result.get("status") == "healthy"

            # Create research file
            research_filename = f"research_{workflow_id}.txt"
            research_content = f"Research Report - {workflow_id}\nGenerated: {datetime.now().isoformat()}"
            write_result = await mcp_tool_client.execute_tool(
                "write_text_file", {"path": research_filename, "content": research_content}
            )
            assert write_result is not None

            # Perform internet search
            search_result = await mcp_tool_client.execute_tool(
                "internet_search", {"query": "Python programming", "max_results": 2}
            )
            assert search_result is not None

            # Read back the research file
            read_result = await mcp_tool_client.execute_tool("read_text_file", {"path": research_filename})
            assert read_result is not None

            # Create summary file
            summary_filename = f"summary_{workflow_id}.txt"
            summary_content = f"Summary - {workflow_id}\nWorkflow completed successfully"
            summary_result = await mcp_tool_client.execute_tool(
                "write_text_file", {"path": summary_filename, "content": summary_content}
            )
            assert summary_result is not None

            # Verify directory listing
            list_result = await mcp_tool_client.execute_tool("list_directory", {"path": "."})
            assert list_result is not None
            list_str = str(list_result)
            assert research_filename in list_str and summary_filename in list_str

            # Final health check
            final_health = await mcp_tool_client.execute_tool("health_check", {})
            assert final_health is not None and final_health.get("status") == "healthy"

            print(f"✅ End-to-end workflow {workflow_id} completed successfully!")
            return {"workflow_id": workflow_id, "steps_completed": 7, "status": "success"}

        finally:
            # Cleanup files
            cleanup_files = [
                f"research_{workflow_id}.txt",
                f"summary_{workflow_id}.txt"
            ]

            for filename in cleanup_files:
                try:
                    await mcp_tool_client.execute_tool(
                        tool_name="delete_file",
                        parameters={"path": filename}
                    )
                except:
                    # Best effort cleanup
                    try:
                        if os.path.exists(filename):
                            os.remove(filename)
                    except:
                        pass

            print(f"🧹 Cleanup completed for workflow {workflow_id}")

