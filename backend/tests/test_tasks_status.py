"""
Tasks API status and result retrieval tests.

This module contains tests for task status monitoring,
result retrieval, and error handling for missing tasks.
"""

import pytest
import time
from uuid import uuid4, UUID
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from fastapi import status


@pytest.mark.api
class TestTasksStatus:
    """Test suite for task status and result endpoints."""

    @pytest.mark.asyncio
    async def test_get_task_status_endpoint_success(self, async_client: AsyncClient):
        """Test successful task status retrieval."""
        # First create a task
        task_request = {
            "title": "Status Test Task",
            "description": "Task for testing status endpoint",
            "task_type": "executive_brief",
            "priority": "medium"
        }

        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]

        # Get task status
        response = await async_client.get(f"/api/v1/tasks/{task_id}/status")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["task_id"] == task_id
        assert data["status"] in ["pending", "running", "completed", "failed"]
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_get_task_status_not_found(self, async_client: AsyncClient):
        """Test task status retrieval for non-existent task."""
        fake_task_id = str(uuid4())
        response = await async_client.get(f"/api/v1/tasks/{fake_task_id}/status")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "not found" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_task_result_endpoint_success(self, async_client: AsyncClient):
        """Test successful task result retrieval."""
        # Create a task
        task_request = {
            "title": "Result Test Task",
            "description": "Task for testing result endpoint",
            "task_type": "executive_brief",
            "priority": "medium"
        }

        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]

        # Mock the task as completed with results
        with patch("app.services.task_manager.task_manager.get_task_result") as mock_get_result:
            mock_get_result.return_value = {
                "task_id": task_id,
                "status": "completed",
                "result": {
                    "summary": "Executive brief completed successfully",
                    "sections": ["Market Analysis", "Competitive Landscape"],
                    "recommendations": ["Focus on Q3 growth", "Expand market share"]
                },
                "completion_time": time.time()
            }

            response = await async_client.get(f"/api/v1/tasks/{task_id}/result")

            assert response.status_code == status.HTTP_200_OK
            data = response.json()

            assert data["task_id"] == task_id
            assert data["status"] == "completed"
            assert "result" in data
            assert data["result"]["summary"] is not None

    @pytest.mark.asyncio
    async def test_get_task_result_not_found(self, async_client: AsyncClient):
        """Test task result retrieval for non-existent task."""
        fake_task_id = str(uuid4())
        response = await async_client.get(f"/api/v1/tasks/{fake_task_id}/result")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_task_operations_with_invalid_uuid(self, async_client: AsyncClient):
        """Test task operations with invalid UUID format."""
        invalid_uuid = "not-a-valid-uuid"

        # Test status endpoint
        status_response = await async_client.get(f"/api/v1/tasks/{invalid_uuid}/status")
        assert status_response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Test result endpoint
        result_response = await async_client.get(f"/api/v1/tasks/{invalid_uuid}/result")
        assert result_response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Test cancel endpoint
        cancel_response = await async_client.post(f"/api/v1/tasks/{invalid_uuid}/cancel")
        assert cancel_response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_task_api_with_correlation_id(self, async_client: AsyncClient):
        """Test task API endpoints properly handle correlation IDs."""
        correlation_id = str(uuid4())

        # Create task with correlation ID
        task_request = {
            "title": "Correlation Test Task",
            "description": "Task for testing correlation ID handling",
            "task_type": "executive_brief",
            "priority": "medium"
        }

        headers = {"X-Correlation-ID": correlation_id}
        response = await async_client.post("/api/v1/tasks", json=task_request, headers=headers)

        assert response.status_code == status.HTTP_201_CREATED
        task_id = response.json()["task_id"]

        # Check that correlation ID is preserved in responses
        status_response = await async_client.get(f"/api/v1/tasks/{task_id}/status", headers=headers)
        assert status_response.status_code == status.HTTP_200_OK

        # Correlation ID should be in response headers
        assert status_response.headers.get("X-Correlation-ID") == correlation_id