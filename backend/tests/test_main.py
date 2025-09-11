"""
Tests for main FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient


def test_health_check(client: TestClient):
    """Test health check endpoint."""
    response = client.get("/api/v1/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "mycelis-backend"
    assert data["version"] == "0.1.0"
    assert data["environment"] == "test"
    assert "timestamp" in data


def test_readiness_check(client: TestClient):
    """Test readiness check endpoint."""
    response = client.get("/api/v1/readyz")
    # Readiness can return 200, 503, etc depending on component health
    assert response.status_code in [200, 503]  
    data = response.json()
    
    if response.status_code == 200:
        # Success case - direct response
        health_data = data
        assert health_data["service"] == "mycelis-backend"
        assert health_data["version"] == "0.1.0"
        assert health_data["environment"] == "test"
        assert "timestamp" in health_data
        assert "status" in health_data
        assert "components" in health_data
        
        # Ensure we have expected components
        component_names = [comp["name"] for comp in health_data["components"]]
        expected_components = ["database", "redis", "nats", "ai_models", "leader_election"]
        for comp in expected_components:
            assert comp in component_names
    else:
        # 503 case - structured error response
        assert "error" in data
        assert data["path"] == "/api/v1/readyz"
        assert data["method"] == "GET"
        assert "timestamp" in data


@pytest.mark.asyncio
async def test_health_check_async(async_client: AsyncClient):
    """Test health check endpoint with async client."""
    response = await async_client.get("/api/v1/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "mycelis-backend"
    assert data["version"] == "0.1.0"
    assert data["environment"] == "test"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_readiness_check_async(async_client: AsyncClient):
    """Test readiness check endpoint with async client."""
    response = await async_client.get("/api/v1/readyz")
    # Readiness can return 200, 503, etc depending on component health
    assert response.status_code in [200, 503]
    data = response.json()
    
    if response.status_code == 200:
        # Success case - direct response
        health_data = data
        assert health_data["service"] == "mycelis-backend"
        assert health_data["version"] == "0.1.0"
        assert health_data["environment"] == "test"
        assert "timestamp" in health_data
        assert "status" in health_data
        assert "components" in health_data
        
        # Ensure we have expected components
        component_names = [comp["name"] for comp in health_data["components"]]
        expected_components = ["database", "redis", "nats", "ai_models", "leader_election"]
        for comp in expected_components:
            assert comp in component_names
    else:
        # 503 case - structured error response
        assert "error" in data
        assert data["path"] == "/api/v1/readyz"
        assert data["method"] == "GET"
        assert "timestamp" in data