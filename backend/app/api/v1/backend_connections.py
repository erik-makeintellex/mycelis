"""
Backend Connections API endpoints.

This module provides REST API endpoints for managing backend connections
including CRUD operations, health checks, and connection testing.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.services.backend_connection_service import BackendConnectionService
from app.schemas.backend_connection import (
    BackendConnectionCreate,
    BackendConnectionUpdate,
    BackendConnectionResponse,
    BackendConnectionList,
    TestConnectionRequest,
    TestConnectionResponse,
    HealthCheckResponse
)

router = APIRouter()


def get_backend_connection_service(db: AsyncSession = Depends(get_session)) -> BackendConnectionService:
    """Dependency to get backend connection service."""
    return BackendConnectionService(db)


@router.post(
    "/",
    response_model=BackendConnectionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Backend Connection",
    description="Create a new backend connection for vLLM, Ollama, LM Studio, or external APIs"
)
async def create_backend_connection(
    connection_data: BackendConnectionCreate,
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> BackendConnectionResponse:
    """Create a new backend connection."""
    try:
        return await service.create_connection(connection_data, created_by="api_user")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create connection")


@router.get(
    "/",
    response_model=BackendConnectionList,
    summary="List Backend Connections",
    description="Get a paginated list of backend connections with optional filtering"
)
async def list_backend_connections(
    skip: int = Query(0, ge=0, description="Number of connections to skip"),
    limit: int = Query(100, ge=1, le=500, description="Maximum number of connections to return"),
    connection_type: Optional[str] = Query(None, description="Filter by connection type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> BackendConnectionList:
    """List backend connections with optional filtering and pagination."""
    try:
        return await service.list_connections(
            skip=skip,
            limit=limit,
            connection_type=connection_type,
            is_active=is_active
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to list connections")


@router.get(
    "/{connection_id}",
    response_model=BackendConnectionResponse,
    summary="Get Backend Connection",
    description="Get a specific backend connection by ID"
)
async def get_backend_connection(
    connection_id: UUID,
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> BackendConnectionResponse:
    """Get a backend connection by ID."""
    try:
        connection = await service.get_connection(connection_id)
        if not connection:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection not found")
        return connection
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get connection")


@router.put(
    "/{connection_id}",
    response_model=BackendConnectionResponse,
    summary="Update Backend Connection",
    description="Update an existing backend connection"
)
async def update_backend_connection(
    connection_id: UUID,
    update_data: BackendConnectionUpdate,
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> BackendConnectionResponse:
    """Update a backend connection."""
    try:
        connection = await service.update_connection(connection_id, update_data)
        if not connection:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection not found")
        return connection
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update connection")


@router.delete(
    "/{connection_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Backend Connection",
    description="Delete a backend connection (only if not in use by any agent personas)"
)
async def delete_backend_connection(
    connection_id: UUID,
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> None:
    """Delete a backend connection."""
    try:
        success = await service.delete_connection(connection_id)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection not found")
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete connection")


@router.post(
    "/{connection_id}/test",
    response_model=TestConnectionResponse,
    summary="Test Backend Connection",
    description="Test a backend connection by sending a test message"
)
async def test_backend_connection(
    connection_id: UUID,
    test_request: TestConnectionRequest,
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> TestConnectionResponse:
    """Test a backend connection."""
    try:
        return await service.test_connection(connection_id, test_request)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to test connection")


@router.get(
    "/{connection_id}/health",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Get health status of a backend connection"
)
async def get_connection_health(
    connection_id: UUID,
    service: BackendConnectionService = Depends(get_backend_connection_service)
) -> HealthCheckResponse:
    """Get health status of a backend connection."""
    try:
        connection = await service.get_connection(connection_id)
        if not connection:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connection not found")

        return HealthCheckResponse(
            connection_id=connection.connection_id,
            status=connection.health_status,
            response_time_ms=connection.health_details.response_time_ms,
            available_models=connection.health_details.model_availability,
            error_message=connection.health_details.last_error,
            checked_at=connection.last_health_check or connection.updated_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get health status")


@router.get(
    "/types/supported",
    response_model=List[str],
    summary="Get Supported Types",
    description="Get list of supported backend connection types"
)
async def get_supported_connection_types() -> List[str]:
    """Get list of supported backend connection types."""
    return ["vllm", "ollama", "lm_studio", "external_api"]


@router.get(
    "/templates",
    response_model=List[dict],
    summary="Get Connection Templates",
    description="Get pre-configured templates for common backend setups"
)
async def get_connection_templates() -> List[dict]:
    """Get connection templates for common setups."""
    templates = [
        {
            "name": "Local Ollama",
            "connection_type": "ollama",
            "category": "local",
            "description": "Standard local Ollama installation",
            "default_config": {
                "host": "localhost",
                "port": 11434,
                "use_ssl": False,
                "verify_ssl": False,
                "ollama_config": {
                    "keep_alive": "5m",
                    "temperature": 0.7,
                    "num_ctx": 2048
                }
            }
        },
        {
            "name": "Local vLLM Server",
            "connection_type": "vllm",
            "category": "local",
            "description": "Local vLLM server with OpenAI-compatible API",
            "default_config": {
                "host": "localhost",
                "port": 8000,
                "use_ssl": False,
                "verify_ssl": False,
                "vllm_config": {
                    "tensor_parallel_size": 1,
                    "gpu_memory_utilization": 0.9,
                    "max_model_len": 4096,
                    "api_version": "v1"
                }
            }
        },
        {
            "name": "Local LM Studio",
            "connection_type": "lm_studio",
            "category": "local",
            "description": "Local LM Studio server",
            "default_config": {
                "host": "localhost",
                "port": 1234,
                "use_ssl": False,
                "verify_ssl": False,
                "lm_studio_config": {
                    "max_tokens": 4096,
                    "temperature": 0.7,
                    "tools_enabled": True
                }
            }
        },
        {
            "name": "Anthropic Claude",
            "connection_type": "external_api",
            "category": "cloud",
            "description": "Anthropic Claude API",
            "default_config": {
                "base_url": "https://api.anthropic.com",
                "use_ssl": True,
                "verify_ssl": True,
                "external_api_config": {
                    "provider_type": "anthropic",
                    "api_version": "2023-06-01",
                    "max_tokens": 4096,
                    "timeout": 30
                }
            }
        },
        {
            "name": "OpenAI GPT",
            "connection_type": "external_api",
            "category": "cloud",
            "description": "OpenAI GPT API",
            "default_config": {
                "base_url": "https://api.openai.com",
                "use_ssl": True,
                "verify_ssl": True,
                "external_api_config": {
                    "provider_type": "openai",
                    "api_version": "v1",
                    "max_tokens": 4096,
                    "timeout": 30
                }
            }
        }
    ]
    return templates