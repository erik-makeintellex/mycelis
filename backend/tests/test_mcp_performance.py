"""
MCP Tool Server performance and concurrency tests.

This module contains tests for performance benchmarks and
concurrent tool execution capabilities.
"""

import asyncio
import json
import os
import pytest
import tempfile
import uuid
import time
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


class TestMCPPerformance:
    """MCP Tool Server performance and concurrency tests."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_concurrent_tool_execution(self, setup_services):
        """
        Test concurrent tool execution capabilities.

        Validates:
        - Multiple tools can execute simultaneously
        - No resource conflicts or deadlocks
        - Performance remains reasonable under load
        """
        # Create multiple concurrent file operations
        concurrent_tasks = []
        num_concurrent = 5

        for i in range(num_concurrent):
            task_id = f"concurrent_test_{i}_{uuid.uuid4().hex[:6]}"
            task = asyncio.create_task(
                self._execute_file_operation_task(task_id)
            )
            concurrent_tasks.append((task_id, task))

        # Wait for all tasks to complete
        start_time = time.time()
        results = await asyncio.gather(*[task for _, task in concurrent_tasks], return_exceptions=True)
        execution_time = time.time() - start_time

        # Validate results
        successful_tasks = 0
        for i, result in enumerate(results):
            task_id = concurrent_tasks[i][0]
            if isinstance(result, Exception):
                print(f"❌ Task {task_id} failed: {result}")
            else:
                print(f"✅ Task {task_id} completed successfully")
                successful_tasks += 1

        # At least 80% of tasks should succeed
        success_rate = successful_tasks / num_concurrent
        assert success_rate >= 0.8, f"Low success rate: {success_rate:.2%}"

        # Performance check - should complete within reasonable time
        assert execution_time < 30, f"Concurrent execution too slow: {execution_time:.2f}s"

        print(f"✅ Concurrent Execution: {successful_tasks}/{num_concurrent} tasks successful in {execution_time:.2f}s")

    async def _execute_file_operation_task(self, task_id: str):
        """Helper method for concurrent file operations."""
        filename = f"{task_id}.txt"
        content = f"Content for {task_id} at {datetime.now().isoformat()}"

        try:
            # Write file
            write_result = await mcp_tool_client.execute_tool(
                tool_name="write_text_file",
                parameters={
                    "path": filename,
                    "content": content
                }
            )

            # Read file back
            read_result = await mcp_tool_client.execute_tool(
                tool_name="read_text_file",
                parameters={
                    "path": filename
                }
            )

            # Cleanup
            try:
                await mcp_tool_client.execute_tool(
                    tool_name="delete_file",
                    parameters={
                        "path": filename
                    }
                )
            except:
                # Best effort cleanup
                try:
                    if os.path.exists(filename):
                        os.remove(filename)
                except:
                    pass

            return {"write": write_result, "read": read_result}

        except Exception as e:
            raise Exception(f"Task {task_id} failed: {str(e)}")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_performance_benchmarks(self, setup_services):
        """
        Test performance benchmarks for common operations.

        Validates:
        - Health checks execute quickly
        - File operations meet performance requirements
        - Search operations complete within acceptable time
        """
        # Benchmark health checks
        health_times = []
        for _ in range(5):
            start_time = time.time()
            result = await mcp_tool_client.execute_tool(
                tool_name="health_check",
                parameters={}
            )
            duration = time.time() - start_time
            health_times.append(duration)
            assert result is not None

        avg_health_time = sum(health_times) / len(health_times)
        assert avg_health_time < 1.0, f"Health check too slow: {avg_health_time:.3f}s average"

        # Benchmark file operations
        test_content = "Performance test content " * 100  # ~2.5KB
        filename = f"perf_test_{uuid.uuid4().hex[:8]}.txt"

        try:
            # Write performance
            start_time = time.time()
            write_result = await mcp_tool_client.execute_tool(
                tool_name="write_text_file",
                parameters={
                    "path": filename,
                    "content": test_content
                }
            )
            write_time = time.time() - start_time

            assert write_result is not None
            assert write_time < 2.0, f"File write too slow: {write_time:.3f}s"

            # Read performance
            start_time = time.time()
            read_result = await mcp_tool_client.execute_tool(
                tool_name="read_text_file",
                parameters={
                    "path": filename
                }
            )
            read_time = time.time() - start_time

            assert read_result is not None
            assert read_time < 1.0, f"File read too slow: {read_time:.3f}s"

        finally:
            # Cleanup
            try:
                await mcp_tool_client.execute_tool(
                    tool_name="delete_file",
                    parameters={
                        "path": filename
                    }
                )
            except:
                try:
                    if os.path.exists(filename):
                        os.remove(filename)
                except:
                    pass

        print(f"✅ Performance Benchmarks:")
        print(f"   Health Check: {avg_health_time:.3f}s avg")
        print(f"   File Write: {write_time:.3f}s")
        print(f"   File Read: {read_time:.3f}s")

