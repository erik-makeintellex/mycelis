"""
Tasks API integration and concurrent operation tests.

This module contains tests for concurrent operations,
leader election integration, and advanced integration scenarios.
"""

import pytest
import time
import asyncio
from uuid import uuid4, UUID
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from fastapi import status


@pytest.mark.api
class TestTasksIntegration:
    """Test suite for task integration and concurrent operations."""

    @pytest.mark.asyncio
    async def test_concurrent_task_operations(self, async_client: AsyncClient):
        """Test concurrent task creation and operations."""
        # Create multiple tasks concurrently
        async def create_task(task_num):
            task_request = {
                "title": f"Concurrent Task {task_num}",
                "description": f"Task {task_num} for concurrency testing",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            return await async_client.post("/api/v1/tasks", json=task_request)

        # Create 10 tasks concurrently
        start_time = time.time()
        responses = await asyncio.gather(*[create_task(i) for i in range(10)])
        end_time = time.time()

        # All tasks should be created successfully
        for response in responses:
            assert response.status_code == status.HTTP_201_CREATED

        # Concurrent creation should be reasonably fast
        total_time = end_time - start_time
        assert total_time < 3.0, f"Concurrent task creation took too long: {total_time:.2f}s"

        # Extract task IDs for further testing
        task_ids = [response.json()["task_id"] for response in responses]

        # Test concurrent status checks
        async def check_status(task_id):
            return await async_client.get(f"/api/v1/tasks/{task_id}/status")

        status_responses = await asyncio.gather(*[check_status(task_id) for task_id in task_ids])

        # All status checks should succeed
        for response in status_responses:
            assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_task_api_with_leader_election(self, async_client: AsyncClient):
        """Test task API behavior with leader election integration."""
        # Create a task that requires leader election coordination
        task_request = {
            "title": "Leader Election Test Task",
            "description": "Task for testing leader election integration",
            "task_type": "executive_brief",
            "priority": "high",
            "parameters": {
                "requires_coordination": True,
                "distributed": True
            }
        }

        response = await async_client.post("/api/v1/tasks", json=task_request)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        task_id = data["task_id"]

        # Verify task is created with proper leader election metadata
        status_response = await async_client.get(f"/api/v1/tasks/{task_id}/status")
        assert status_response.status_code == status.HTTP_200_OK
        status_data = status_response.json()

        # Task should be properly queued in distributed system
        assert status_data["status"] in ["pending", "running"]

    @pytest.mark.asyncio
    async def test_task_lifecycle_integration(self, async_client: AsyncClient):
        """Test complete task lifecycle with all API endpoints."""
        # Step 1: Create a task
        task_request = {
            "title": "Lifecycle Test Task",
            "description": "Complete lifecycle integration test",
            "task_type": "executive_brief",
            "priority": "medium",
            "parameters": {"test_mode": True}
        }

        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]

        # Step 2: Check initial status
        status_response = await async_client.get(f"/api/v1/tasks/{task_id}/status")
        assert status_response.status_code == status.HTTP_200_OK
        assert status_response.json()["status"] == "pending"

        # Step 3: Verify task appears in listing
        list_response = await async_client.get("/api/v1/tasks")
        assert list_response.status_code == status.HTTP_200_OK
        task_ids_in_list = [task["task_id"] for task in list_response.json()["tasks"]]
        assert task_id in task_ids_in_list

        # Step 4: Test cancellation
        cancel_response = await async_client.post(f"/api/v1/tasks/{task_id}/cancel")
        assert cancel_response.status_code == status.HTTP_200_OK

        # Step 5: Verify cancelled status
        final_status = await async_client.get(f"/api/v1/tasks/{task_id}/status")
        assert final_status.status_code == status.HTTP_200_OK
        assert final_status.json()["status"] == "cancelled"

    @pytest.mark.asyncio
    async def test_task_error_handling_integration(self, async_client: AsyncClient):
        """Test task API error handling in integration scenarios."""
        # Test invalid task creation scenarios
        invalid_requests = [
            {},  # Empty request
            {"title": ""},  # Empty title
            {"title": "Valid", "task_type": "invalid"},  # Invalid task type
            {"title": "Valid", "priority": "invalid"},  # Invalid priority
        ]

        for invalid_request in invalid_requests:
            response = await async_client.post("/api/v1/tasks", json=invalid_request)
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Test operations on non-existent tasks
        fake_task_id = str(uuid4())

        operations = [
            ("GET", f"/api/v1/tasks/{fake_task_id}/status"),
            ("GET", f"/api/v1/tasks/{fake_task_id}/result"),
            ("POST", f"/api/v1/tasks/{fake_task_id}/cancel"),
        ]

        for method, endpoint in operations:
            if method == "GET":
                response = await async_client.get(endpoint)
            else:
                response = await async_client.post(endpoint)

            assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_task_api_resource_cleanup(self, async_client: AsyncClient):
        """Test that task API properly handles resource cleanup."""
        # Create several tasks
        task_ids = []
        for i in range(5):
            task_request = {
                "title": f"Cleanup Test Task {i}",
                "description": f"Task {i} for cleanup testing",
                "task_type": "executive_brief",
                "priority": "low"
            }
            response = await async_client.post("/api/v1/tasks", json=task_request)
            assert response.status_code == status.HTTP_201_CREATED
            task_ids.append(response.json()["task_id"])

        # Cancel all tasks
        for task_id in task_ids:
            cancel_response = await async_client.post(f"/api/v1/tasks/{task_id}/cancel")
            assert cancel_response.status_code == status.HTTP_200_OK

        # Verify all are cancelled
        for task_id in task_ids:
            status_response = await async_client.get(f"/api/v1/tasks/{task_id}/status")
            assert status_response.status_code == status.HTTP_200_OK
            assert status_response.json()["status"] == "cancelled"

        # List should still show cancelled tasks
        list_response = await async_client.get("/api/v1/tasks")
        assert list_response.status_code == status.HTTP_200_OK

        # Should include our cancelled tasks
        listed_task_ids = [task["task_id"] for task in list_response.json()["tasks"]]
        for task_id in task_ids:
            assert task_id in listed_task_ids