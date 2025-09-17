"""
Tasks API creation and validation tests.

This module contains tests for task creation endpoints,
validation scenarios, and team assignment functionality.
"""

import pytest
import time
from uuid import uuid4, UUID
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from fastapi import status


@pytest.mark.api
class TestTasksCreation:
    """Test suite for task creation endpoints."""

    @pytest.mark.asyncio
    async def test_create_task_endpoint_success(self, async_client: AsyncClient):
        """Test successful task creation."""
        task_request = {
            "title": "Executive Brief for Q3 Planning",
            "description": "Generate comprehensive executive briefing for Q3 strategic planning session",
            "task_type": "executive_brief",
            "priority": "high",
            "parameters": {
                "company_name": "ACME Corp",
                "focus_areas": ["market_analysis", "competitive_landscape"],
                "timeframe": "Q3 2024"
            },
            "deadline": time.time() + 86400  # 24 hours from now
        }

        response = await async_client.post("/api/v1/tasks", json=task_request)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()

        assert "task_id" in data
        assert data["message"] == "Task created successfully"
        assert data["status"] == "pending"
        assert UUID(data["task_id"])  # Validates UUID format
        assert data["estimated_completion_time"] > 0

    @pytest.mark.asyncio
    async def test_create_task_with_team_assignment(self, async_client: AsyncClient):
        """Test task creation with specific team assignment."""
        # First deploy a team
        team_config = {
            "name": "Test Executive Briefing Team",
            "description": "Team for testing task assignment",
            "agents": [
                {"name": "Test Researcher", "role": "researcher"},
                {"name": "Test Analyzer", "role": "analyzer"}
            ]
        }

        team_response = await async_client.post("/api/v1/teams/deploy", json=team_config)
        assert team_response.status_code == status.HTTP_201_CREATED
        team_data = team_response.json()
        team_id = team_data["team_id"]

        # Create task with team assignment
        task_request = {
            "title": "Team-Assigned Executive Brief",
            "description": "Executive brief assigned to specific team",
            "task_type": "executive_brief",
            "team_id": team_id,
            "priority": "medium"
        }

        response = await async_client.post("/api/v1/tasks", json=task_request)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["team_id"] == team_id

    @pytest.mark.asyncio
    async def test_create_task_validation_error(self, async_client: AsyncClient):
        """Test task creation with validation errors."""
        invalid_request = {
            "title": "",  # Empty title should fail validation
            "task_type": "invalid_type",  # Invalid task type
            "priority": "super_urgent"  # Invalid priority
        }

        response = await async_client.post("/api/v1/tasks", json=invalid_request)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data

    @pytest.mark.asyncio
    async def test_create_task_without_available_teams(self, async_client: AsyncClient):
        """Test task creation when no teams are available."""
        task_request = {
            "title": "Task Without Teams",
            "description": "Task created when no teams available",
            "task_type": "executive_brief",
            "priority": "low"
        }

        response = await async_client.post("/api/v1/tasks", json=task_request)

        # Should still create task but might be queued
        assert response.status_code in [status.HTTP_201_CREATED, status.HTTP_202_ACCEPTED]
        data = response.json()
        assert "task_id" in data

    @pytest.mark.asyncio
    async def test_create_task_with_invalid_deadline(self, async_client: AsyncClient):
        """Test task creation with invalid deadline."""
        task_request = {
            "title": "Task with Past Deadline",
            "description": "Task with deadline in the past",
            "task_type": "executive_brief",
            "deadline": time.time() - 3600  # 1 hour ago
        }

        response = await async_client.post("/api/v1/tasks", json=task_request)

        # Should reject past deadline
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_task_creation_with_team_integration(self, async_client: AsyncClient):
        """Test task creation integrates properly with team management."""
        # Deploy a specialized team
        team_config = {
            "name": "Integration Test Team",
            "description": "Team for integration testing",
            "agents": [
                {"name": "Integration Researcher", "role": "researcher"},
                {"name": "Integration Summarizer", "role": "summarizer"}
            ]
        }

        team_response = await async_client.post("/api/v1/teams/deploy", json=team_config)
        assert team_response.status_code == status.HTTP_201_CREATED
        team_id = team_response.json()["team_id"]

        # Create task assigned to this team
        task_request = {
            "title": "Integration Test Task",
            "description": "Task for testing team integration",
            "task_type": "executive_brief",
            "team_id": team_id,
            "priority": "medium",
            "parameters": {"test": True}
        }

        response = await async_client.post("/api/v1/tasks", json=task_request)
        assert response.status_code == status.HTTP_201_CREATED

        task_data = response.json()
        task_id = task_data["task_id"]

        # Verify task is properly linked to team
        task_status = await async_client.get(f"/api/v1/tasks/{task_id}/status")
        assert task_status.status_code == status.HTTP_200_OK
        status_data = task_status.json()
        assert status_data.get("team_id") == team_id

    @pytest.mark.asyncio
    async def test_task_creation_performance(self, async_client: AsyncClient):
        """Test task creation performance under normal load."""
        task_requests = []
        for i in range(10):
            task_request = {
                "title": f"Performance Test Task {i}",
                "description": f"Task {i} for performance testing",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            task_requests.append(task_request)

        # Measure time to create multiple tasks
        start_time = time.time()

        responses = []
        for task_request in task_requests:
            response = await async_client.post("/api/v1/tasks", json=task_request)
            responses.append(response)

        end_time = time.time()
        total_time = end_time - start_time

        # All tasks should be created successfully
        for response in responses:
            assert response.status_code == status.HTTP_201_CREATED

        # Performance check - should create 10 tasks in reasonable time
        assert total_time < 5.0, f"Task creation took too long: {total_time:.2f}s"
        avg_time = total_time / len(task_requests)
        assert avg_time < 0.5, f"Average task creation time too high: {avg_time:.2f}s"