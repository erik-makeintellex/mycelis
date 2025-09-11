"""
Comprehensive test suite for Tasks API endpoints.

Tests cover task creation, status monitoring, result retrieval, cancellation,
listing with pagination, and error handling scenarios for Phase A.2 validation.
"""

import pytest
import time
from uuid import uuid4, UUID
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from fastapi import status


@pytest.mark.api
class TestTasksAPIEndpoints:
    """Test suite for Tasks API endpoints."""
    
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
        team_request = {
            "team_type": "executive_briefing",
            "name": "Executive Team Alpha",
            "ai_provider": "ollama"
        }
        
        team_response = await async_client.post("/api/v1/teams", json=team_request)
        assert team_response.status_code == status.HTTP_201_CREATED
        team_id = team_response.json()["team_id"]
        
        # Create task assigned to this team
        task_request = {
            "title": "Team-specific Executive Brief",
            "description": "Executive brief assigned to specific team",
            "task_type": "executive_brief",
            "team_id": team_id,
            "priority": "medium",
            "parameters": {
                "company_name": "ACME Corp"
            }
        }
        
        response = await async_client.post("/api/v1/tasks", json=task_request)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        assert "task_id" in data
        assert data["assigned_team_id"] == team_id
    
    @pytest.mark.asyncio
    async def test_create_task_validation_error(self, async_client: AsyncClient):
        """Test task creation with validation errors."""
        invalid_request = {
            "title": "",  # Empty title
            "description": "",  # Empty description
            "task_type": "",  # Empty task type
            "priority": "invalid_priority",
            "deadline": "invalid_timestamp"
        }
        
        response = await async_client.post("/api/v1/tasks", json=invalid_request)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data
    
    @pytest.mark.asyncio
    async def test_get_task_status_endpoint_success(self, async_client: AsyncClient):
        """Test getting task status by ID."""
        # Create a task first
        task_request = {
            "title": "Status Check Task",
            "description": "Task for status checking test",
            "task_type": "executive_brief",
            "priority": "medium"
        }
        
        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]
        
        # Get task status
        response = await async_client.get(f"/api/v1/tasks/{task_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["task_id"] == task_id
        assert data["title"] == "Status Check Task"
        assert data["task_type"] == "executive_brief"
        assert data["status"] in ["pending", "running", "completed", "failed", "cancelled"]
        assert data["priority"] == "medium"
        assert "created_at" in data
        assert "updated_at" in data
        assert "progress_percentage" in data
    
    @pytest.mark.asyncio
    async def test_get_task_status_not_found(self, async_client: AsyncClient):
        """Test getting status of non-existent task."""
        fake_task_id = str(uuid4())
        
        response = await async_client.get(f"/api/v1/tasks/{fake_task_id}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_get_task_result_endpoint_success(self, async_client: AsyncClient):
        """Test getting task result."""
        # Create and simulate completed task
        task_request = {
            "title": "Result Retrieval Task",
            "description": "Task for result retrieval test",
            "task_type": "executive_brief",
            "priority": "medium"
        }
        
        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]
        
        # Get task result (may be pending if task not completed)
        response = await async_client.get(f"/api/v1/tasks/{task_id}/result")
        
        # Should succeed regardless of completion status
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_202_ACCEPTED]
        data = response.json()
        
        assert "task_id" in data
        assert data["task_id"] == task_id
        assert "status" in data
        
        if response.status_code == status.HTTP_200_OK:
            # Task completed, result available
            assert "result" in data
            assert "completed_at" in data
        else:
            # Task still processing
            assert data["status"] in ["pending", "running"]
    
    @pytest.mark.asyncio
    async def test_get_task_result_not_found(self, async_client: AsyncClient):
        """Test getting result of non-existent task."""
        fake_task_id = str(uuid4())
        
        response = await async_client.get(f"/api/v1/tasks/{fake_task_id}/result")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_cancel_task_endpoint_success(self, async_client: AsyncClient):
        """Test successful task cancellation."""
        # Create a task
        task_request = {
            "title": "Task to Cancel",
            "description": "This task will be cancelled",
            "task_type": "executive_brief",
            "priority": "low"
        }
        
        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]
        
        # Cancel the task
        response = await async_client.post(f"/api/v1/tasks/{task_id}/cancel")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["message"] == "Task cancellation requested"
        assert data["task_id"] == task_id
        assert data["status"] == "cancelling"
        
        # Verify task status changed
        status_response = await async_client.get(f"/api/v1/tasks/{task_id}")
        assert status_response.status_code == status.HTTP_200_OK
        status_data = status_response.json()
        assert status_data["status"] in ["cancelling", "cancelled"]
    
    @pytest.mark.asyncio
    async def test_cancel_task_not_found(self, async_client: AsyncClient):
        """Test cancelling non-existent task."""
        fake_task_id = str(uuid4())
        
        response = await async_client.post(f"/api/v1/tasks/{fake_task_id}/cancel")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_cancel_completed_task(self, async_client: AsyncClient):
        """Test attempting to cancel already completed task."""
        # Create a task
        task_request = {
            "title": "Completed Task",
            "description": "Task that is already completed",
            "task_type": "executive_brief"
        }
        
        create_response = await async_client.post("/api/v1/tasks", json=task_request)
        assert create_response.status_code == status.HTTP_201_CREATED
        task_id = create_response.json()["task_id"]
        
        # Simulate task completion (would be done by task engine)
        # For testing, just attempt cancellation
        response = await async_client.post(f"/api/v1/tasks/{task_id}/cancel")
        
        # Should handle gracefully - either accept cancellation or return error
        assert response.status_code in [
            status.HTTP_200_OK,  # Cancellation accepted
            status.HTTP_409_CONFLICT  # Task already completed
        ]
    
    @pytest.mark.asyncio
    async def test_list_tasks_endpoint_empty(self, async_client: AsyncClient):
        """Test listing tasks when no tasks exist."""
        response = await async_client.get("/api/v1/tasks")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "tasks" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert isinstance(data["tasks"], list)
        assert data["total"] >= 0
    
    @pytest.mark.asyncio
    async def test_list_tasks_with_data(self, async_client: AsyncClient):
        """Test listing tasks with created tasks."""
        # Create multiple tasks
        task_requests = [
            {
                "title": "Executive Brief Task 1",
                "description": "First executive brief",
                "task_type": "executive_brief",
                "priority": "high"
            },
            {
                "title": "Market Analysis Task",
                "description": "Market analysis task",
                "task_type": "market_analysis", 
                "priority": "medium"
            },
            {
                "title": "Executive Brief Task 2",
                "description": "Second executive brief",
                "task_type": "executive_brief",
                "priority": "low"
            }
        ]
        
        created_tasks = []
        for request in task_requests:
            response = await async_client.post("/api/v1/tasks", json=request)
            assert response.status_code == status.HTTP_201_CREATED
            created_tasks.append(response.json()["task_id"])
        
        # List tasks
        response = await async_client.get("/api/v1/tasks")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert len(data["tasks"]) >= 3
        assert data["total"] >= 3
        
        # Verify task data structure
        for task in data["tasks"]:
            assert "task_id" in task
            assert "title" in task
            assert "task_type" in task
            assert "status" in task
            assert "priority" in task
            assert "created_at" in task
    
    @pytest.mark.asyncio
    async def test_list_tasks_with_filtering(self, async_client: AsyncClient):
        """Test listing tasks with filtering parameters."""
        # Create tasks of different types and priorities
        tasks_data = [
            {"task_type": "executive_brief", "priority": "high", "title": "High Priority Brief"},
            {"task_type": "market_analysis", "priority": "medium", "title": "Market Analysis"},
            {"task_type": "executive_brief", "priority": "low", "title": "Low Priority Brief"}
        ]
        
        for task_data in tasks_data:
            request = {
                "title": task_data["title"],
                "description": f"Description for {task_data['title']}",
                "task_type": task_data["task_type"],
                "priority": task_data["priority"]
            }
            response = await async_client.post("/api/v1/tasks", json=request)
            assert response.status_code == status.HTTP_201_CREATED
        
        # Filter by task type
        response = await async_client.get("/api/v1/tasks?task_type=executive_brief")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        for task in data["tasks"]:
            assert task["task_type"] == "executive_brief"
        
        # Filter by priority
        response = await async_client.get("/api/v1/tasks?priority=high")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        for task in data["tasks"]:
            assert task["priority"] == "high"
        
        # Filter by status
        response = await async_client.get("/api/v1/tasks?status=pending")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        for task in data["tasks"]:
            assert task["status"] == "pending"
    
    @pytest.mark.asyncio
    async def test_list_tasks_with_pagination(self, async_client: AsyncClient):
        """Test listing tasks with pagination parameters."""
        # Create several tasks
        for i in range(7):
            task_request = {
                "title": f"Pagination Test Task {i}",
                "description": f"Task {i} for pagination testing",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            response = await async_client.post("/api/v1/tasks", json=task_request)
            assert response.status_code == status.HTTP_201_CREATED
        
        # Test pagination
        response = await async_client.get("/api/v1/tasks?page=1&page_size=3")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["page"] == 1
        assert data["page_size"] == 3
        assert len(data["tasks"]) <= 3
        assert data["total"] >= 7
        
        # Test second page
        response = await async_client.get("/api/v1/tasks?page=2&page_size=3")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["page"] == 2
        assert len(data["tasks"]) <= 3


@pytest.mark.api
class TestTasksAPIErrorHandling:
    """Test error handling in Tasks API."""
    
    @pytest.mark.asyncio
    async def test_create_task_without_available_teams(self, async_client: AsyncClient):
        """Test task creation when no teams are available."""
        task_request = {
            "title": "No Teams Available Task",
            "description": "Task created when no teams available",
            "task_type": "executive_brief"
        }
        
        # Mock no available teams
        with patch('app.services.team_manager.get_available_teams', return_value=[]):
            response = await async_client.post("/api/v1/tasks", json=task_request)
            
            # Should either queue task or return service unavailable
            assert response.status_code in [
                status.HTTP_201_CREATED,  # Queued for later
                status.HTTP_503_SERVICE_UNAVAILABLE  # No teams available
            ]
    
    @pytest.mark.asyncio
    async def test_create_task_with_invalid_deadline(self, async_client: AsyncClient):
        """Test task creation with invalid deadline."""
        task_request = {
            "title": "Invalid Deadline Task",
            "description": "Task with past deadline",
            "task_type": "executive_brief",
            "deadline": time.time() - 86400  # 24 hours ago
        }
        
        response = await async_client.post("/api/v1/tasks", json=task_request)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "deadline" in str(data["detail"]).lower()
    
    @pytest.mark.asyncio
    async def test_task_operations_with_invalid_uuid(self, async_client: AsyncClient):
        """Test task operations with malformed UUIDs."""
        invalid_uuid = "not-a-valid-uuid"
        
        # Test various endpoints with invalid UUID
        endpoints = [
            ("GET", f"/api/v1/tasks/{invalid_uuid}"),
            ("GET", f"/api/v1/tasks/{invalid_uuid}/result"),
            ("POST", f"/api/v1/tasks/{invalid_uuid}/cancel")
        ]
        
        for method, url in endpoints:
            if method == "GET":
                response = await async_client.get(url)
            else:
                response = await async_client.post(url)
            
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    @pytest.mark.asyncio
    async def test_concurrent_task_operations(self, async_client: AsyncClient):
        """Test concurrent task operations don't interfere."""
        import asyncio
        
        # Create multiple tasks concurrently
        task_requests = [
            {
                "title": f"Concurrent Task {i}",
                "description": f"Concurrent task {i}",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            for i in range(5)
        ]
        
        async def create_task(request):
            return await async_client.post("/api/v1/tasks", json=request)
        
        responses = await asyncio.gather(*[create_task(req) for req in task_requests])
        
        # All creations should succeed
        for response in responses:
            assert response.status_code == status.HTTP_201_CREATED
        
        # All task IDs should be unique
        task_ids = [resp.json()["task_id"] for resp in responses]
        assert len(set(task_ids)) == len(task_ids)  # All unique


@pytest.mark.api
class TestTasksAPIIntegration:
    """Integration tests for Tasks API with other components."""
    
    @pytest.mark.asyncio
    async def test_task_creation_with_team_integration(self, async_client: AsyncClient):
        """Test task creation integrates properly with team management."""
        # Deploy a team first
        team_request = {
            "team_type": "executive_briefing",
            "name": "Integration Test Team",
            "ai_provider": "ollama"
        }
        
        team_response = await async_client.post("/api/v1/teams", json=team_request)
        assert team_response.status_code == status.HTTP_201_CREATED
        team_id = team_response.json()["team_id"]
        
        # Create task for this team
        task_request = {
            "title": "Integration Test Task",
            "description": "Task for team integration testing",
            "task_type": "executive_brief",
            "team_id": team_id
        }
        
        response = await async_client.post("/api/v1/tasks", json=task_request)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["assigned_team_id"] == team_id
    
    @pytest.mark.asyncio
    async def test_task_api_with_leader_election(self, async_client: AsyncClient):
        """Test task operations work correctly with leader election."""
        with patch('app.services.leader_election.leader_election') as mock_leader:
            mock_leader.is_leader.return_value = True
            
            task_request = {
                "title": "Leader Election Test Task",
                "description": "Task for leader election testing",
                "task_type": "executive_brief"
            }
            
            response = await async_client.post("/api/v1/tasks", json=task_request)
            
            assert response.status_code == status.HTTP_201_CREATED
    
    @pytest.mark.asyncio
    async def test_task_api_with_correlation_id(self, async_client: AsyncClient):
        """Test task API endpoints include correlation ID in responses."""
        correlation_id = "test-correlation-67890"
        
        task_request = {
            "title": "Correlation ID Test Task",
            "description": "Task for correlation ID testing",
            "task_type": "executive_brief"
        }
        
        response = await async_client.post(
            "/api/v1/tasks",
            json=task_request,
            headers={"x-correlation-id": correlation_id}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.headers.get("x-correlation-id") == correlation_id


@pytest.mark.api
class TestTasksAPIPerformance:
    """Performance tests for Tasks API."""
    
    @pytest.mark.asyncio
    async def test_task_creation_performance(self, async_client: AsyncClient):
        """Test task creation performance under load."""
        import time
        
        task_requests = [
            {
                "title": f"Performance Task {i}",
                "description": f"Performance test task {i}",
                "task_type": "executive_brief",
                "priority": "medium"
            }
            for i in range(10)
        ]
        
        start_time = time.time()
        
        for request in task_requests:
            response = await async_client.post("/api/v1/tasks", json=request)
            assert response.status_code == status.HTTP_201_CREATED
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / 10
        
        # Average task creation should be under 200ms
        assert avg_time < 0.2
    
    @pytest.mark.asyncio
    async def test_list_tasks_performance(self, async_client: AsyncClient):
        """Test task listing performance with pagination."""
        start_time = time.time()
        
        response = await async_client.get("/api/v1/tasks?page_size=50")
        
        end_time = time.time()
        
        assert response.status_code == status.HTTP_200_OK
        assert (end_time - start_time) < 1.0  # Should respond within 1 second