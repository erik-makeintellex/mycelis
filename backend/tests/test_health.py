"""
Tests for health check endpoints.

Comprehensive testing of liveness and readiness probes with mocked dependencies.
"""

import pytest
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient
from fastapi import status


class TestHealthEndpoints:
    """Test suite for health check endpoints."""
    
    @pytest.mark.asyncio
    async def test_liveness_probe_success(self, async_client: AsyncClient):
        """Test that liveness probe returns healthy status."""
        response = await async_client.get("/api/v1/healthz")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["status"] == "healthy"
        assert data["service"] == "mycelis-backend"
        assert "timestamp" in data
        assert "version" in data
        assert "environment" in data
    
    @pytest.mark.asyncio
    async def test_readiness_probe_all_healthy(self, async_client: AsyncClient):
        """Test readiness probe when all components are healthy."""
        with patch("app.api.v1.health.check_database") as mock_db, \
             patch("app.api.v1.health.check_redis") as mock_redis, \
             patch("app.api.v1.health.check_nats") as mock_nats, \
             patch("app.api.v1.health.check_ai_models") as mock_ai, \
             patch("app.api.v1.health.check_leader_election") as mock_leader:
            
            # Mock all components as healthy
            mock_db.return_value = AsyncMock(
                name="database",
                status="healthy",
                response_time_ms=50.0,
                details={"connected": True},
                error="",
            )
            mock_redis.return_value = AsyncMock(
                name="redis",
                status="healthy",
                response_time_ms=25.0,
                details={"version": "7.0.0"},
                error="",
            )
            mock_nats.return_value = AsyncMock(
                name="nats",
                status="healthy",
                response_time_ms=30.0,
                details={"streams": 0},
                error="",
            )
            mock_ai.return_value = AsyncMock(
                name="ai_models",
                status="healthy",
                response_time_ms=100.0,
                details={"ai_mode": "local"},
                error="",
            )
            mock_leader.return_value = AsyncMock(
                name="leader_election",
                status="healthy",
                response_time_ms=15.0,
                details={"running": True},
                error="",
            )
            
            response = await async_client.get("/api/v1/readyz")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["status"] == "healthy"
            assert data["service"] == "mycelis-backend"
            assert len(data["components"]) == 5
            assert data["summary"]["healthy"] == 5
            assert data["summary"]["unhealthy"] == 0
    
    @pytest.mark.asyncio
    async def test_readiness_probe_degraded_system(self, async_client: AsyncClient):
        """Test readiness probe when system is degraded but operational."""
        with patch("app.api.v1.health.check_database") as mock_db, \
             patch("app.api.v1.health.check_redis") as mock_redis, \
             patch("app.api.v1.health.check_nats") as mock_nats, \
             patch("app.api.v1.health.check_ai_models") as mock_ai, \
             patch("app.api.v1.health.check_leader_election") as mock_leader:
            
            # Mock mixed component health
            mock_db.return_value = AsyncMock(
                name="database",
                status="healthy",
                response_time_ms=50.0,
                details={"connected": True},
                error="",
            )
            mock_redis.return_value = AsyncMock(
                name="redis",
                status="degraded",
                response_time_ms=1500.0,
                details={"version": "7.0.0"},
                error="High latency detected",
            )
            mock_nats.return_value = AsyncMock(
                name="nats",
                status="healthy",
                response_time_ms=30.0,
                details={"streams": 0},
                error="",
            )
            mock_ai.return_value = AsyncMock(
                name="ai_models",
                status="degraded",
                response_time_ms=100.0,
                details={"ai_mode": "local", "models_unavailable": ["ollama"]},
                error="",
            )
            mock_leader.return_value = AsyncMock(
                name="leader_election",
                status="healthy",
                response_time_ms=15.0,
                details={"running": True},
                error="",
            )
            
            response = await async_client.get("/api/v1/readyz")
            
            # Should return 200 for degraded system (still operational)
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["status"] == "degraded"
            assert data["summary"]["healthy"] == 3
            assert data["summary"]["degraded"] == 2
    
    @pytest.mark.asyncio
    async def test_readiness_probe_unhealthy_system(self, async_client: AsyncClient):
        """Test readiness probe when system has critical failures."""
        with patch("app.api.v1.health.check_database") as mock_db, \
             patch("app.api.v1.health.check_redis") as mock_redis, \
             patch("app.api.v1.health.check_nats") as mock_nats, \
             patch("app.api.v1.health.check_ai_models") as mock_ai, \
             patch("app.api.v1.health.check_leader_election") as mock_leader:
            
            # Mock database as unhealthy (critical failure)
            mock_db.return_value = AsyncMock(
                name="database",
                status="unhealthy",
                response_time_ms=5000.0,
                details={},
                error="Connection timeout",
            )
            mock_redis.return_value = AsyncMock(
                name="redis",
                status="healthy",
                response_time_ms=25.0,
                details={"version": "7.0.0"},
                error="",
            )
            mock_nats.return_value = AsyncMock(
                name="nats",
                status="healthy",
                response_time_ms=30.0,
                details={"streams": 0},
                error="",
            )
            mock_ai.return_value = AsyncMock(
                name="ai_models",
                status="healthy",
                response_time_ms=100.0,
                details={"ai_mode": "local"},
                error="",
            )
            mock_leader.return_value = AsyncMock(
                name="leader_election",
                status="healthy",
                response_time_ms=15.0,
                details={"running": True},
                error="",
            )
            
            response = await async_client.get("/api/v1/readyz")
            
            # Should return 503 for unhealthy system
            assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
            data = response.json()
            
            assert data["detail"]["status"] == "unhealthy"
            assert data["detail"]["summary"]["healthy"] == 4
            assert data["detail"]["summary"]["unhealthy"] == 1
    
    @pytest.mark.asyncio
    async def test_component_health_database(self, async_client: AsyncClient):
        """Test individual database component health check."""
        with patch("app.api.v1.health.check_database") as mock_db:
            mock_db.return_value = AsyncMock(
                name="database",
                status="healthy",
                response_time_ms=45.0,
                details={"connected": True, "version": "PostgreSQL 15.1"},
                error="",
            )
            
            response = await async_client.get("/api/v1/health/components/database")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["name"] == "database"
            assert data["status"] == "healthy"
            assert data["response_time_ms"] == 45.0
            assert "version" in data["details"]
    
    @pytest.mark.asyncio
    async def test_component_health_redis(self, async_client: AsyncClient):
        """Test individual Redis component health check."""
        with patch("app.api.v1.health.check_redis") as mock_redis:
            mock_redis.return_value = AsyncMock(
                name="redis",
                status="healthy",
                response_time_ms=20.0,
                details={
                    "version": "7.0.0",
                    "connected_clients": 5,
                    "used_memory_human": "2.50M",
                },
                error="",
            )
            
            response = await async_client.get("/api/v1/health/components/redis")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["name"] == "redis"
            assert data["status"] == "healthy"
            assert data["details"]["version"] == "7.0.0"
    
    @pytest.mark.asyncio
    async def test_component_health_nats(self, async_client: AsyncClient):
        """Test individual NATS component health check."""
        with patch("app.api.v1.health.check_nats") as mock_nats:
            mock_nats.return_value = AsyncMock(
                name="nats",
                status="healthy",
                response_time_ms=35.0,
                details={
                    "streams": 2,
                    "consumers": 5,
                    "memory": 1024,
                    "storage": 4096,
                },
                error="",
            )
            
            response = await async_client.get("/api/v1/health/components/nats")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["name"] == "nats"
            assert data["status"] == "healthy"
            assert data["details"]["streams"] == 2
    
    @pytest.mark.asyncio
    async def test_component_health_ai_models_local(self, async_client: AsyncClient):
        """Test AI models health check in local mode."""
        with patch("app.api.v1.health.check_ai_models") as mock_ai:
            mock_ai.return_value = AsyncMock(
                name="ai_models",
                status="healthy",
                response_time_ms=150.0,
                details={
                    "ai_mode": "local",
                    "air_gapped": False,
                    "models_available": ["ollama:llama2", "localai:gpt-3.5"],
                    "models_unavailable": [],
                    "ollama_status": "healthy",
                    "localai_status": "healthy",
                },
                error="",
            )
            
            response = await async_client.get("/api/v1/health/components/ai_models")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["name"] == "ai_models"
            assert data["status"] == "healthy"
            assert len(data["details"]["models_available"]) == 2
    
    @pytest.mark.asyncio
    async def test_component_health_ai_models_air_gapped(self, async_client: AsyncClient):
        """Test AI models health check in air-gapped mode."""
        with patch("app.api.v1.health.check_ai_models") as mock_ai:
            mock_ai.return_value = AsyncMock(
                name="ai_models",
                status="healthy",
                response_time_ms=50.0,
                details={
                    "ai_mode": "local",
                    "air_gapped": True,
                    "models_available": [],
                    "models_unavailable": [],
                },
                error="",
            )
            
            response = await async_client.get("/api/v1/health/components/ai_models")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["name"] == "ai_models"
            assert data["status"] == "healthy"
            assert data["details"]["air_gapped"] is True
    
    @pytest.mark.asyncio
    async def test_component_health_leader_election(self, async_client: AsyncClient):
        """Test leader election component health check."""
        with patch("app.api.v1.health.check_leader_election") as mock_leader:
            mock_leader.return_value = AsyncMock(
                name="leader_election",
                status="healthy",
                response_time_ms=10.0,
                details={
                    "running": True,
                    "status": "leader",
                    "instance_id": "test-leader-123",
                    "hostname": "mycelis-backend-1",
                    "current_term": 5,
                    "redis_connected": True,
                },
                error="",
            )
            
            response = await async_client.get("/api/v1/health/components/leader_election")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            
            assert data["name"] == "leader_election"
            assert data["status"] == "healthy"
            assert data["details"]["status"] == "leader"
    
    @pytest.mark.asyncio
    async def test_component_health_invalid_component(self, async_client: AsyncClient):
        """Test health check for non-existent component."""
        response = await async_client.get("/api/v1/health/components/invalid_component")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_component_health_unhealthy_component(self, async_client: AsyncClient):
        """Test health check for unhealthy component returns 503."""
        with patch("app.api.v1.health.check_database") as mock_db:
            mock_db.return_value = AsyncMock(
                name="database",
                status="unhealthy",
                response_time_ms=10000.0,
                details={},
                error="Database connection failed",
            )
            
            response = await async_client.get("/api/v1/health/components/database")
            
            assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
            data = response.json()
            assert data["name"] == "database"
            assert data["status"] == "unhealthy"
            assert "connection failed" in data["error"].lower()
    
    @pytest.mark.asyncio
    async def test_health_checks_with_correlation_id(self, async_client: AsyncClient):
        """Test that health checks include correlation IDs in responses."""
        correlation_id = "test-correlation-12345"
        
        response = await async_client.get(
            "/api/v1/healthz",
            headers={"x-correlation-id": correlation_id}
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.headers.get("x-correlation-id") == correlation_id
    
    @pytest.mark.asyncio
    async def test_readiness_probe_exception_handling(self, async_client: AsyncClient):
        """Test readiness probe handles exceptions gracefully."""
        with patch("app.api.v1.health.check_database") as mock_db:
            # Mock an exception during health check
            mock_db.side_effect = Exception("Unexpected database error")
            
            # Mock other components as healthy
            with patch("app.api.v1.health.check_redis") as mock_redis, \
                 patch("app.api.v1.health.check_nats") as mock_nats, \
                 patch("app.api.v1.health.check_ai_models") as mock_ai, \
                 patch("app.api.v1.health.check_leader_election") as mock_leader:
                
                mock_redis.return_value = AsyncMock(name="redis", status="healthy", response_time_ms=25.0, details={}, error="")
                mock_nats.return_value = AsyncMock(name="nats", status="healthy", response_time_ms=30.0, details={}, error="")
                mock_ai.return_value = AsyncMock(name="ai_models", status="healthy", response_time_ms=100.0, details={}, error="")
                mock_leader.return_value = AsyncMock(name="leader_election", status="healthy", response_time_ms=15.0, details={}, error="")
                
                response = await async_client.get("/api/v1/readyz")
                
                # Should handle the exception and return appropriate status
                assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
                data = response.json()
                
                # Check that the exception was handled properly
                assert data["detail"]["status"] == "unhealthy"
                # Should still have the other healthy components
                assert data["detail"]["summary"]["healthy"] == 4