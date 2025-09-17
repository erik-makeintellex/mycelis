"""
Tasks API management tests including cancellation, listing, and pagination.

This module contains tests for task management operations
like cancellation, listing with filters, and pagination.
"""

import pytest
import time
from uuid import uuid4, UUID
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from fastapi import status


@pytest.mark.api
class TestTasksManagement:
    """Test suite for task management operations."""

    @pytest.mark.asyncio
    async def test_cancel_task_endpoint_success(self, async_client: AsyncClient):
        """Test successful task cancellation."""
        # Create a task
        task_request = {
            "title": "Cancel Test Task",
            "description": "Task for testing cancellation",
            "task_type": "executive_brief",
            "priority": "medium"
        }

        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]

        # Cancel the task
        response = await async_client.post(f"/api/v1/tasks/{task_id}/cancel")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["message"] == "Task cancelled successfully"
        assert data["task_id"] == task_id

        # Verify task status is cancelled
        status_response = await async_client.get(f"/api/v1/tasks/{task_id}/status")
        status_data = status_response.json()
        assert status_data["status"] == "cancelled"

    @pytest.mark.asyncio
    async def test_cancel_task_not_found(self, async_client: AsyncClient):
        """Test cancellation of non-existent task."""
        fake_task_id = str(uuid4())
        response = await async_client.post(f"/api/v1/tasks/{fake_task_id}/cancel")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_cancel_completed_task(self, async_client: AsyncClient):
        """Test cancellation of already completed task."""
        # Create and mock complete a task
        task_request = {
            "title": "Completed Task",
            "description": "Task that is already completed",
            "task_type": "executive_brief",
            "priority": "medium"
        }

        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        task_id = create_response.json()["task_id"]

        # Mock task as completed
        with patch("app.services.task_manager.task_manager.get_task_status") as mock_status:
            mock_status.return_value = {"status": "completed"}

            response = await async_client.post(f"/api/v1/tasks/{task_id}/cancel")

            # Should not be able to cancel completed task
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            data = response.json()
            assert "cannot be cancelled" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_list_tasks_endpoint_empty(self, async_client: AsyncClient):
        """Test listing tasks when no tasks exist."""
        response = await async_client.get("/api/v1/tasks")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert "tasks" in data
        assert isinstance(data["tasks"], list)
        assert data["total"] >= 0
        assert data["page"] == 1
        assert data["per_page"] == 20  # Default page size
        assert data["total_pages"] >= 0

    @pytest.mark.asyncio
    async def test_list_tasks_with_data(self, async_client: AsyncClient):
        """Test listing tasks with existing data."""
        # Create multiple tasks
        task_titles = ["Task A", "Task B", "Task C"]
        created_tasks = []

        for title in task_titles:
            task_request = {
                "title": title,
                "description": f"Description for {title}",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            response = await async_client.post("/api/v1/tasks", json=task_request)
            assert response.status_code == status.HTTP_201_CREATED
            created_tasks.append(response.json()["task_id"])

        # List tasks
        response = await async_client.get("/api/v1/tasks")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert len(data["tasks"]) >= len(task_titles)
        assert data["total"] >= len(task_titles)

        # Check that our created tasks are in the list
        task_ids_in_response = [task["task_id"] for task in data["tasks"]]
        for task_id in created_tasks:
            assert task_id in task_ids_in_response

    @pytest.mark.asyncio
    async def test_list_tasks_with_filtering(self, async_client: AsyncClient):
        """Test task listing with status filtering."""
        # Create tasks with different priorities
        high_priority_task = {
            "title": "High Priority Task",
            "description": "High priority executive brief",
            "task_type": "executive_brief",
            "priority": "high"
        }

        low_priority_task = {
            "title": "Low Priority Task",
            "description": "Low priority executive brief",
            "task_type": "executive_brief",
            "priority": "low"
        }

        high_response = await async_client.post("/api/v1/tasks", json=high_priority_task)
        low_response = await async_client.post("/api/v1/tasks", json=low_priority_task)

        assert high_response.status_code == status.HTTP_201_CREATED
        assert low_response.status_code == status.HTTP_201_CREATED

        # Filter by priority
        response = await async_client.get("/api/v1/tasks?priority=high")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Should contain at least our high priority task
        assert data["total"] >= 1
        high_priority_tasks = [task for task in data["tasks"] if task.get("priority") == "high"]
        assert len(high_priority_tasks) >= 1

    @pytest.mark.asyncio
    async def test_list_tasks_with_pagination(self, async_client: AsyncClient):
        """Test task listing with pagination."""
        # Create enough tasks to test pagination
        for i in range(25):  # More than default page size of 20
            task_request = {
                "title": f"Pagination Test Task {i}",
                "description": f"Task {i} for pagination testing",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            response = await async_client.post("/api/v1/tasks", json=task_request)
            assert response.status_code == status.HTTP_201_CREATED

        # Test first page
        page1_response = await async_client.get("/api/v1/tasks?page=1&per_page=10")
        assert page1_response.status_code == status.HTTP_200_OK
        page1_data = page1_response.json()

        assert page1_data["page"] == 1
        assert page1_data["per_page"] == 10
        assert len(page1_data["tasks"]) <= 10
        assert page1_data["total"] >= 25

        # Test second page
        page2_response = await async_client.get("/api/v1/tasks?page=2&per_page=10")
        assert page2_response.status_code == status.HTTP_200_OK
        page2_data = page2_response.json()

        assert page2_data["page"] == 2
        assert page2_data["per_page"] == 10

        # Ensure different tasks on different pages
        page1_ids = {task["task_id"] for task in page1_data["tasks"]}
        page2_ids = {task["task_id"] for task in page2_data["tasks"]}
        assert page1_ids.isdisjoint(page2_ids)  # No overlap between pages

    @pytest.mark.asyncio
    async def test_list_tasks_performance(self, async_client: AsyncClient):
        """Test task listing performance with larger datasets."""
        # Create multiple tasks for performance testing
        for i in range(50):
            task_request = {
                "title": f"Performance Task {i}",
                "description": f"Task {i} for performance testing",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            await async_client.post("/api/v1/tasks", json=task_request)

        # Measure listing performance
        start_time = time.time()
        response = await async_client.get("/api/v1/tasks?per_page=50")
        end_time = time.time()

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Performance check
        query_time = end_time - start_time
        assert query_time < 2.0, f"Task listing took too long: {query_time:.2f}s"
        assert data["total"] >= 50