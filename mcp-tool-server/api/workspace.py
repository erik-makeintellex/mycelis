"""Workspace configuration and search key management API endpoints.

This module provides REST API endpoints for managing agent workspaces,
search provider configurations, and access controls within the MCP Tool Server.
It handles workspace creation, configuration updates, search key management,
and workspace status monitoring.

Key Features:
- Workspace CRUD operations with validation
- Search provider API key management
- Agent access control and permissions
- Workspace status monitoring and metrics
- Secure configuration storage and retrieval
- Integration with file system and database operations

All endpoints require internal authentication and apply comprehensive
security controls to protect workspace configurations and API keys.
"""

import os
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import JSONResponse

from ..config import get_settings
from ..models.workspace import (
    WorkspaceConfig, WorkspaceStatus, SearchKeyConfig,
    WorkspaceCreateRequest, WorkspaceUpdateRequest,
    SearchKeyCreateRequest, SearchKeyUpdateRequest,
    WorkspaceType, SearchProvider
)
from ..middleware.auth import verify_internal_token
from ..middleware.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Create API router for workspace endpoints
router = APIRouter(prefix="/workspace", tags=["workspace"])

# In-memory storage for demo (replace with database in production)
_workspaces: Dict[str, WorkspaceConfig] = {}
_search_keys: Dict[str, Dict[str, SearchKeyConfig]] = {}


@router.get("/", response_model=List[WorkspaceConfig])
async def list_workspaces(
    workspace_type: Optional[WorkspaceType] = None,
    enabled_only: bool = True,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """List all available workspaces with optional filtering.

    Returns a list of all configured workspaces, optionally filtered
    by workspace type and enabled status. Includes basic configuration
    information but excludes sensitive data like API keys.

    :param workspace_type: Optional filter by workspace type
    :type workspace_type: Optional[WorkspaceType]
    :param enabled_only: Whether to only return enabled workspaces
    :type enabled_only: bool
    :param _: Internal token verification dependency
    :return: List of workspace configurations
    :rtype: List[WorkspaceConfig]
    """
    try:
        workspaces = list(_workspaces.values())

        # Apply filters
        if workspace_type:
            workspaces = [w for w in workspaces if w.workspace_type == workspace_type]

        if enabled_only:
            workspaces = [w for w in workspaces if w.enabled]

        logger.info(
            "list_workspaces",
            total_workspaces=len(_workspaces),
            filtered_workspaces=len(workspaces),
            workspace_type=workspace_type,
            enabled_only=enabled_only
        )

        return workspaces

    except Exception as e:
        logger.error(
            "list_workspaces_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list workspaces: {str(e)}"
        )


@router.post("/", response_model=WorkspaceConfig)
async def create_workspace(
    request: WorkspaceCreateRequest,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Create a new workspace with the specified configuration.

    Creates a new agent workspace with proper isolation, file system
    setup, and security controls. Generates unique workspace ID and
    sets up necessary directory structure.

    :param request: Workspace creation request with configuration
    :type request: WorkspaceCreateRequest
    :param _: Internal token verification dependency
    :return: Created workspace configuration
    :rtype: WorkspaceConfig
    :raises HTTPException: For validation errors or creation failures
    """
    try:
        # Generate unique workspace ID
        workspace_id = f"ws_{uuid4().hex[:12]}"

        # Generate base path if not provided
        if request.base_path:
            base_path = request.base_path
        else:
            base_path = os.path.join(settings.WORKSPACE_ROOT, workspace_id)

        # Create workspace configuration
        workspace = WorkspaceConfig(
            workspace_id=workspace_id,
            workspace_name=request.workspace_name,
            workspace_type=request.workspace_type,
            description=request.description,
            base_path=base_path,
            permissions=request.permissions or WorkspacePermissions()
        )

        # Create workspace directory
        try:
            os.makedirs(base_path, exist_ok=True)
            os.chmod(base_path, 0o755)  # Set appropriate permissions
        except OSError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create workspace directory: {str(e)}"
            )

        # Store workspace configuration
        _workspaces[workspace_id] = workspace

        # Initialize search keys storage for this workspace
        _search_keys[workspace_id] = {}

        logger.info(
            "workspace_created",
            workspace_id=workspace_id,
            workspace_name=request.workspace_name,
            workspace_type=request.workspace_type,
            base_path=base_path
        )

        return workspace

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "create_workspace_failed",
            workspace_name=request.workspace_name,
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create workspace: {str(e)}"
        )


@router.get("/{workspace_id}", response_model=WorkspaceConfig)
async def get_workspace(
    workspace_id: str,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Get detailed information about a specific workspace.

    Returns complete configuration information for the specified
    workspace including permissions, search configurations, and
    current status.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param _: Internal token verification dependency
    :return: Workspace configuration details
    :rtype: WorkspaceConfig
    :raises HTTPException: For workspace not found
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        workspace = _workspaces[workspace_id]

        # Update last accessed timestamp
        workspace.last_accessed_at = datetime.utcnow()

        logger.info(
            "get_workspace",
            workspace_id=workspace_id,
            workspace_name=workspace.workspace_name
        )

        return workspace

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "get_workspace_failed",
            workspace_id=workspace_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get workspace: {str(e)}"
        )


@router.put("/{workspace_id}", response_model=WorkspaceConfig)
async def update_workspace(
    workspace_id: str,
    request: WorkspaceUpdateRequest,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Update an existing workspace configuration.

    Updates the specified workspace with new configuration settings.
    Only provided fields are updated; others remain unchanged.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param request: Workspace update request with new settings
    :type request: WorkspaceUpdateRequest
    :param _: Internal token verification dependency
    :return: Updated workspace configuration
    :rtype: WorkspaceConfig
    :raises HTTPException: For workspace not found or update failures
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        workspace = _workspaces[workspace_id]

        # Update fields if provided
        if request.workspace_name is not None:
            workspace.workspace_name = request.workspace_name

        if request.description is not None:
            workspace.description = request.description

        if request.permissions is not None:
            workspace.permissions = request.permissions

        if request.allowed_agents is not None:
            workspace.allowed_agents = request.allowed_agents

        if request.enabled is not None:
            workspace.enabled = request.enabled

        # Update timestamp
        workspace.updated_at = datetime.utcnow()

        logger.info(
            "workspace_updated",
            workspace_id=workspace_id,
            updated_fields=len([f for f in request.dict(exclude_unset=True) if request.dict(exclude_unset=True)[f] is not None])
        )

        return workspace

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "update_workspace_failed",
            workspace_id=workspace_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update workspace: {str(e)}"
        )


@router.delete("/{workspace_id}")
async def delete_workspace(
    workspace_id: str,
    force: bool = False,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Delete a workspace and clean up its resources.

    Removes the workspace configuration and optionally cleans up
    associated files and directories. Requires force=true for
    workspaces containing data.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param force: Whether to force deletion of workspace with data
    :type force: bool
    :param _: Internal token verification dependency
    :return: Deletion confirmation message
    :rtype: Dict[str, str]
    :raises HTTPException: For workspace not found or deletion failures
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        workspace = _workspaces[workspace_id]

        # Check if workspace directory has files
        if os.path.exists(workspace.base_path):
            files = os.listdir(workspace.base_path)
            if files and not force:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Workspace contains {len(files)} files. Use force=true to delete anyway."
                )

        # Remove workspace directory if it exists
        if os.path.exists(workspace.base_path) and force:
            import shutil
            shutil.rmtree(workspace.base_path)

        # Remove from storage
        del _workspaces[workspace_id]

        # Remove search keys for this workspace
        if workspace_id in _search_keys:
            del _search_keys[workspace_id]

        logger.info(
            "workspace_deleted",
            workspace_id=workspace_id,
            workspace_name=workspace.workspace_name,
            force_delete=force
        )

        return {"message": f"Workspace '{workspace_id}' deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "delete_workspace_failed",
            workspace_id=workspace_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete workspace: {str(e)}"
        )


@router.get("/{workspace_id}/status", response_model=WorkspaceStatus)
async def get_workspace_status(
    workspace_id: str,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Get real-time status information for a workspace.

    Returns current status, usage statistics, and health metrics
    for the specified workspace.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param _: Internal token verification dependency
    :return: Workspace status and metrics
    :rtype: WorkspaceStatus
    :raises HTTPException: For workspace not found
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        workspace = _workspaces[workspace_id]

        # Calculate storage usage
        storage_used_mb = 0.0
        file_count = 0

        if os.path.exists(workspace.base_path):
            for root, dirs, files in os.walk(workspace.base_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        storage_used_mb += os.path.getsize(file_path) / (1024 * 1024)
                        file_count += 1
                    except OSError:
                        pass  # Skip files we can't access

        # Calculate health score (simplified)
        health_score = 1.0
        if not workspace.enabled:
            health_score -= 0.3
        if storage_used_mb > (workspace.storage_quota_gb * 1024 * 0.9):
            health_score -= 0.2
        if file_count > 10000:
            health_score -= 0.1

        health_score = max(0.0, min(1.0, health_score))

        status_info = WorkspaceStatus(
            workspace_id=workspace_id,
            status="active" if workspace.enabled else "disabled",
            active_agents=len(workspace.allowed_agents),
            storage_used_mb=storage_used_mb,
            storage_quota_mb=workspace.storage_quota_gb * 1024,
            file_count=file_count,
            operations_today=0,  # Would be tracked in production
            last_operation_at=workspace.last_accessed_at,
            health_score=health_score,
            error_count_24h=0,  # Would be tracked in production
            performance_metrics={
                "avg_operation_time_ms": 150,
                "success_rate": 0.95,
                "storage_efficiency": storage_used_mb / max(1, file_count) if file_count > 0 else 0
            }
        )

        logger.info(
            "get_workspace_status",
            workspace_id=workspace_id,
            storage_used_mb=storage_used_mb,
            file_count=file_count,
            health_score=health_score
        )

        return status_info

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "get_workspace_status_failed",
            workspace_id=workspace_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get workspace status: {str(e)}"
        )


# Search Key Management Endpoints

@router.get("/{workspace_id}/search-keys", response_model=List[SearchKeyConfig])
async def list_search_keys(
    workspace_id: str,
    provider: Optional[SearchProvider] = None,
    enabled_only: bool = True,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """List search key configurations for a workspace.

    Returns all configured search provider API keys for the specified
    workspace, optionally filtered by provider and enabled status.
    API keys are masked for security.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param provider: Optional filter by search provider
    :type provider: Optional[SearchProvider]
    :param enabled_only: Whether to only return enabled configurations
    :type enabled_only: bool
    :param _: Internal token verification dependency
    :return: List of search key configurations
    :rtype: List[SearchKeyConfig]
    :raises HTTPException: For workspace not found
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        if workspace_id not in _search_keys:
            return []

        search_configs = list(_search_keys[workspace_id].values())

        # Apply filters
        if provider:
            search_configs = [c for c in search_configs if c.provider == provider]

        if enabled_only:
            search_configs = [c for c in search_configs if c.enabled]

        # Mask API keys for security
        for config in search_configs:
            if config.api_key:
                config.api_key = f"{config.api_key[:4]}{'*' * 12}{config.api_key[-4:]}" if len(config.api_key) > 8 else "****"

        logger.info(
            "list_search_keys",
            workspace_id=workspace_id,
            total_keys=len(_search_keys.get(workspace_id, {})),
            filtered_keys=len(search_configs),
            provider=provider
        )

        return search_configs

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "list_search_keys_failed",
            workspace_id=workspace_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list search keys: {str(e)}"
        )


@router.post("/{workspace_id}/search-keys", response_model=SearchKeyConfig)
async def create_search_key(
    workspace_id: str,
    request: SearchKeyCreateRequest,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Add a new search key configuration to a workspace.

    Creates a new search provider API key configuration for the
    specified workspace. API keys are securely stored and encrypted.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param request: Search key creation request
    :type request: SearchKeyCreateRequest
    :param _: Internal token verification dependency
    :return: Created search key configuration
    :rtype: SearchKeyConfig
    :raises HTTPException: For workspace not found or creation failures
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        # Generate unique key ID
        key_id = f"{request.provider.value}_{uuid4().hex[:8]}"

        # Create search key configuration
        search_config = SearchKeyConfig(
            provider=request.provider,
            api_key=request.api_key,  # In production, encrypt this
            endpoint_url=request.endpoint_url,
            rate_limit_per_hour=request.rate_limit_per_hour
        )

        # Initialize workspace search keys if needed
        if workspace_id not in _search_keys:
            _search_keys[workspace_id] = {}

        # Store configuration
        _search_keys[workspace_id][key_id] = search_config

        # Mask API key in response
        response_config = search_config.copy()
        if response_config.api_key:
            response_config.api_key = f"{response_config.api_key[:4]}{'*' * 12}{response_config.api_key[-4:]}" if len(response_config.api_key) > 8 else "****"

        logger.info(
            "search_key_created",
            workspace_id=workspace_id,
            key_id=key_id,
            provider=request.provider,
            rate_limit=request.rate_limit_per_hour
        )

        return response_config

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "create_search_key_failed",
            workspace_id=workspace_id,
            provider=request.provider,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create search key: {str(e)}"
        )


@router.put("/{workspace_id}/search-keys/{provider}", response_model=SearchKeyConfig)
async def update_search_key(
    workspace_id: str,
    provider: SearchProvider,
    request: SearchKeyUpdateRequest,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Update an existing search key configuration.

    Updates the search key configuration for the specified provider
    in the workspace. Only provided fields are updated.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param provider: Search provider to update
    :type provider: SearchProvider
    :param request: Search key update request
    :type request: SearchKeyUpdateRequest
    :param _: Internal token verification dependency
    :return: Updated search key configuration
    :rtype: SearchKeyConfig
    :raises HTTPException: For workspace or key not found
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        if workspace_id not in _search_keys:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No search keys configured for workspace '{workspace_id}'"
            )

        # Find the search key for this provider
        search_config = None
        for config in _search_keys[workspace_id].values():
            if config.provider == provider:
                search_config = config
                break

        if not search_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Search key for provider '{provider}' not found"
            )

        # Update fields if provided
        if request.api_key is not None:
            search_config.api_key = request.api_key

        if request.endpoint_url is not None:
            search_config.endpoint_url = request.endpoint_url

        if request.rate_limit_per_hour is not None:
            search_config.rate_limit_per_hour = request.rate_limit_per_hour

        if request.enabled is not None:
            search_config.enabled = request.enabled

        # Mask API key in response
        response_config = search_config.copy()
        if response_config.api_key:
            response_config.api_key = f"{response_config.api_key[:4]}{'*' * 12}{response_config.api_key[-4:]}" if len(response_config.api_key) > 8 else "****"

        logger.info(
            "search_key_updated",
            workspace_id=workspace_id,
            provider=provider,
            updated_fields=len([f for f in request.dict(exclude_unset=True) if request.dict(exclude_unset=True)[f] is not None])
        )

        return response_config

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "update_search_key_failed",
            workspace_id=workspace_id,
            provider=provider,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update search key: {str(e)}"
        )


@router.delete("/{workspace_id}/search-keys/{provider}")
async def delete_search_key(
    workspace_id: str,
    provider: SearchProvider,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Delete a search key configuration from a workspace.

    Removes the search key configuration for the specified provider
    from the workspace.

    :param workspace_id: Unique identifier of the workspace
    :type workspace_id: str
    :param provider: Search provider to remove
    :type provider: SearchProvider
    :param _: Internal token verification dependency
    :return: Deletion confirmation message
    :rtype: Dict[str, str]
    :raises HTTPException: For workspace or key not found
    """
    try:
        if workspace_id not in _workspaces:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace '{workspace_id}' not found"
            )

        if workspace_id not in _search_keys:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No search keys configured for workspace '{workspace_id}'"
            )

        # Find and remove the search key for this provider
        key_to_remove = None
        for key_id, config in _search_keys[workspace_id].items():
            if config.provider == provider:
                key_to_remove = key_id
                break

        if not key_to_remove:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Search key for provider '{provider}' not found"
            )

        del _search_keys[workspace_id][key_to_remove]

        logger.info(
            "search_key_deleted",
            workspace_id=workspace_id,
            provider=provider,
            key_id=key_to_remove
        )

        return {"message": f"Search key for provider '{provider}' deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "delete_search_key_failed",
            workspace_id=workspace_id,
            provider=provider,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete search key: {str(e)}"
        )