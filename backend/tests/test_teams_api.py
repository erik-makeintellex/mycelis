"""
Comprehensive test suite for Teams API endpoints.

Tests cover team deployment, status management, listing, deletion,
and error handling scenarios for Phase A.2 validation.
"""

import pytest
import time
from uuid import uuid4, UUID
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from fastapi import status


@pytest.mark.api
class TestTeamsAPIEndpoints:
    """Test suite for Teams API endpoints."""
    
    @pytest.mark.asyncio
    async def test_deploy_team_endpoint_success(self, async_client: AsyncClient):
        """Test successful team deployment."""
        team_request = {
            "team_type": "executive_briefing",
            "name": "Executive Briefing Team Alpha",
            "description": "AI team for executive briefings",
            "configuration": {
                "company_name": "ACME Corp",
                "industry": "technology"
            },
            "ai_provider": "ollama",
            "model_name": "llama2:7b"
        }
        
        response = await async_client.post("/api/v1/teams", json=team_request)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        assert "team_id" in data
        assert data["message"] == "Team deployment initiated successfully"
        assert data["status"] == "deploying"
        assert UUID(data["team_id"])  # Validates UUID format
    
    @pytest.mark.asyncio
    async def test_deploy_team_endpoint_validation_error(self, async_client: AsyncClient):
        """Test team deployment with validation errors."""
        invalid_request = {
            "team_type": "",  # Empty team type
            "name": "",       # Empty name
            "ai_provider": "invalid_provider"
        }
        
        response = await async_client.post("/api/v1/teams", json=invalid_request)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data
    
    @pytest.mark.asyncio
    async def test_get_team_status_endpoint_success(self, async_client: AsyncClient):
        """Test getting team status by ID."""
        # First deploy a team
        team_request = {
            "team_type": "executive_briefing",
            "name": "Test Team",
            "description": "Test team for status check"
        }
        
        deploy_response = await async_client.post("/api/v1/teams", json=team_request)
        assert deploy_response.status_code == status.HTTP_201_CREATED
        team_id = deploy_response.json()["team_id"]
        
        # Get team status
        response = await async_client.get(f"/api/v1/teams/{team_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["team_id"] == team_id
        assert data["name"] == "Test Team"
        assert data["team_type"] == "executive_briefing"
        assert data["status"] in ["deploying", "ready", "working", "error", "stopped"]
        assert "created_at" in data
        assert "updated_at" in data
        assert "agents_count" in data
    
    @pytest.mark.asyncio
    async def test_get_team_status_not_found(self, async_client: AsyncClient):
        """Test getting status of non-existent team."""
        fake_team_id = str(uuid4())
        
        response = await async_client.get(f"/api/v1/teams/{fake_team_id}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_get_team_status_invalid_uuid(self, async_client: AsyncClient):
        """Test getting status with invalid UUID format."""
        invalid_uuid = "not-a-valid-uuid"
        
        response = await async_client.get(f"/api/v1/teams/{invalid_uuid}")
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    @pytest.mark.asyncio
    async def test_list_teams_endpoint_empty(self, async_client: AsyncClient):
        """Test listing teams when no teams exist."""
        response = await async_client.get("/api/v1/teams")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "teams" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert isinstance(data["teams"], list)
        assert data["total"] >= 0
    
    @pytest.mark.asyncio
    async def test_list_teams_endpoint_with_data(self, async_client: AsyncClient):
        """Test listing teams with deployed teams."""
        # Deploy multiple teams
        team_requests = [
            {
                "team_type": "executive_briefing",
                "name": "Executive Team 1",
                "ai_provider": "ollama"
            },
            {
                "team_type": "market_analysis",
                "name": "Market Analysis Team",
                "ai_provider": "ollama"
            }
        ]
        
        deployed_teams = []
        for request in team_requests:
            response = await async_client.post("/api/v1/teams", json=request)
            assert response.status_code == status.HTTP_201_CREATED
            deployed_teams.append(response.json()["team_id"])
        
        # List teams
        response = await async_client.get("/api/v1/teams")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert len(data["teams"]) >= 2
        assert data["total"] >= 2
        
        # Verify team data structure
        for team in data["teams"]:
            assert "team_id" in team
            assert "name" in team
            assert "team_type" in team
            assert "status" in team
    
    @pytest.mark.asyncio
    async def test_list_teams_with_filtering(self, async_client: AsyncClient):
        """Test listing teams with filtering parameters."""
        # Deploy teams of different types
        exec_team_request = {
            "team_type": "executive_briefing",
            "name": "Executive Team",
            "ai_provider": "ollama"
        }
        market_team_request = {
            "team_type": "market_analysis", 
            "name": "Market Team",
            "ai_provider": "ollama"
        }
        
        await async_client.post("/api/v1/teams", json=exec_team_request)
        await async_client.post("/api/v1/teams", json=market_team_request)
        
        # Filter by team type
        response = await async_client.get("/api/v1/teams?team_type=executive_briefing")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        # All returned teams should be executive_briefing type
        for team in data["teams"]:
            assert team["team_type"] == "executive_briefing"
    
    @pytest.mark.asyncio
    async def test_list_teams_with_pagination(self, async_client: AsyncClient):
        """Test listing teams with pagination parameters."""
        # Deploy several teams
        for i in range(5):
            team_request = {
                "team_type": "executive_briefing",
                "name": f"Team {i}",
                "ai_provider": "ollama"
            }
            response = await async_client.post("/api/v1/teams", json=team_request)
            assert response.status_code == status.HTTP_201_CREATED
        
        # Test pagination
        response = await async_client.get("/api/v1/teams?page=1&page_size=2")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["teams"]) <= 2
    
    @pytest.mark.asyncio
    async def test_delete_team_endpoint_success(self, async_client: AsyncClient):
        """Test successful team deletion."""
        # Deploy a team first
        team_request = {
            "team_type": "executive_briefing",
            "name": "Team to Delete",
            "ai_provider": "ollama"
        }
        
        deploy_response = await async_client.post("/api/v1/teams", json=team_request)
        assert deploy_response.status_code == status.HTTP_201_CREATED
        team_id = deploy_response.json()["team_id"]
        
        # Delete the team
        response = await async_client.delete(f"/api/v1/teams/{team_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["message"] == "Team deleted successfully"
        assert data["team_id"] == team_id
        
        # Verify team is deleted
        get_response = await async_client.get(f"/api/v1/teams/{team_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_delete_team_not_found(self, async_client: AsyncClient):
        """Test deleting non-existent team."""
        fake_team_id = str(uuid4())
        
        response = await async_client.delete(f"/api/v1/teams/{fake_team_id}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_delete_team_invalid_uuid(self, async_client: AsyncClient):
        """Test deleting team with invalid UUID."""
        invalid_uuid = "not-a-valid-uuid"
        
        response = await async_client.delete(f"/api/v1/teams/{invalid_uuid}")
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.api
class TestTeamsAPIErrorHandling:
    """Test error handling in Teams API."""
    
    @pytest.mark.asyncio
    async def test_deploy_team_ai_provider_unavailable(self, async_client: AsyncClient):
        """Test team deployment when AI provider is unavailable."""
        team_request = {
            "team_type": "executive_briefing",
            "name": "Test Team",
            "ai_provider": "unavailable_provider"
        }
        
        with patch('app.services.ai_provider.check_provider_availability', return_value=False):
            response = await async_client.post("/api/v1/teams", json=team_request)
            
            # Should handle gracefully and return appropriate error
            assert response.status_code in [
                status.HTTP_503_SERVICE_UNAVAILABLE, 
                status.HTTP_400_BAD_REQUEST
            ]
    
    @pytest.mark.asyncio
    async def test_deploy_team_with_large_payload(self, async_client: AsyncClient):
        """Test team deployment with oversized configuration."""
        large_config = {f"param_{i}": "x" * 1000 for i in range(100)}  # Large config
        
        team_request = {
            "team_type": "executive_briefing",
            "name": "Test Team",
            "configuration": large_config
        }
        
        response = await async_client.post("/api/v1/teams", json=team_request)
        
        # Should either succeed or return appropriate error for large payload
        assert response.status_code in [
            status.HTTP_201_CREATED,
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            status.HTTP_400_BAD_REQUEST
        ]
    
    @pytest.mark.asyncio
    async def test_concurrent_team_operations(self, async_client: AsyncClient):
        """Test concurrent team operations don't interfere."""
        import asyncio
        
        # Define team requests
        team_requests = [
            {
                "team_type": "executive_briefing",
                "name": f"Concurrent Team {i}",
                "ai_provider": "ollama"
            }
            for i in range(3)
        ]
        
        # Deploy teams concurrently
        async def deploy_team(request):
            return await async_client.post("/api/v1/teams", json=request)
        
        responses = await asyncio.gather(*[deploy_team(req) for req in team_requests])
        
        # All deployments should succeed
        for response in responses:
            assert response.status_code == status.HTTP_201_CREATED
        
        # All team IDs should be unique
        team_ids = [resp.json()["team_id"] for resp in responses]
        assert len(set(team_ids)) == len(team_ids)  # All unique
    
    @pytest.mark.asyncio
    async def test_team_api_with_correlation_id(self, async_client: AsyncClient):
        """Test team API endpoints include correlation ID in responses."""
        correlation_id = "test-correlation-12345"
        
        team_request = {
            "team_type": "executive_briefing",
            "name": "Test Team with Correlation",
            "ai_provider": "ollama"
        }
        
        response = await async_client.post(
            "/api/v1/teams",
            json=team_request,
            headers={"x-correlation-id": correlation_id}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.headers.get("x-correlation-id") == correlation_id


@pytest.mark.api  
class TestTeamsAPIIntegration:
    """Integration tests for Teams API with other components."""
    
    @pytest.mark.asyncio
    async def test_team_deployment_with_leader_election(self, async_client: AsyncClient):
        """Test team deployment works correctly with leader election."""
        with patch('app.services.leader_election.leader_election') as mock_leader:
            mock_leader.is_leader.return_value = True
            mock_leader.get_leader_info.return_value = None
            
            team_request = {
                "team_type": "executive_briefing",
                "name": "Leadership Test Team",
                "ai_provider": "ollama"
            }
            
            response = await async_client.post("/api/v1/teams", json=team_request)
            
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert "team_id" in data
    
    @pytest.mark.asyncio
    async def test_team_operations_require_healthy_dependencies(self, async_client: AsyncClient):
        """Test team operations handle unhealthy dependencies gracefully."""
        # Mock unhealthy database
        with patch('app.core.database.db_manager.health_check') as mock_db_health:
            mock_db_health.return_value = {"status": "unhealthy"}
            
            team_request = {
                "team_type": "executive_briefing",
                "name": "Dependency Test Team",
                "ai_provider": "ollama"
            }
            
            response = await async_client.post("/api/v1/teams", json=team_request)
            
            # Should handle gracefully - either succeed or return service unavailable
            assert response.status_code in [
                status.HTTP_201_CREATED,
                status.HTTP_503_SERVICE_UNAVAILABLE
            ]


@pytest.mark.api
class TestTeamsAPIPerformance:
    """Performance tests for Teams API."""
    
    @pytest.mark.asyncio
    async def test_list_teams_performance_with_large_dataset(self, async_client: AsyncClient):
        """Test listing teams performance with large number of teams."""
        # This would typically be run against a database with many teams
        # For now, just test the endpoint responds within reasonable time
        
        import time
        start_time = time.time()
        
        response = await async_client.get("/api/v1/teams?page_size=100")
        
        end_time = time.time()
        
        assert response.status_code == status.HTTP_200_OK
        assert (end_time - start_time) < 2.0  # Should respond within 2 seconds
    
    @pytest.mark.asyncio
    async def test_team_status_check_performance(self, async_client: AsyncClient):
        """Test team status check performance."""
        # Deploy a team first
        team_request = {
            "team_type": "executive_briefing", 
            "name": "Performance Test Team",
            "ai_provider": "ollama"
        }
        
        deploy_response = await async_client.post("/api/v1/teams", json=team_request)
        assert deploy_response.status_code == status.HTTP_201_CREATED
        team_id = deploy_response.json()["team_id"]
        
        # Test multiple status checks
        start_time = time.time()
        
        for _ in range(10):
            response = await async_client.get(f"/api/v1/teams/{team_id}")
            assert response.status_code == status.HTTP_200_OK
        
        end_time = time.time()
        avg_response_time = (end_time - start_time) / 10
        
        # Average response time should be under 100ms
        assert avg_response_time < 0.1