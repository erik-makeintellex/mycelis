"""Workspace configuration models for MCP Tool Server.

This module defines the data models for workspace configuration,
search key management, and agent workspace isolation within the
MCP Tool Server. These models ensure proper validation and
type safety for workspace-related operations.

Key Models:
- WorkspaceConfig: Core workspace configuration settings
- SearchKeyConfig: Search engine API key management
- WorkspacePermissions: Agent access control settings
- WorkspaceStatus: Runtime workspace status information
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum

from pydantic import BaseModel, Field, validator


class WorkspaceType(str, Enum):
    """Enumeration of supported workspace types."""

    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"
    SANDBOX = "sandbox"


class SearchProvider(str, Enum):
    """Enumeration of supported search providers."""

    DUCKDUCKGO = "duckduckgo"
    GOOGLE = "google"
    BING = "bing"
    BRAVE = "brave"


class WorkspacePermissions(BaseModel):
    """Agent permissions within a workspace.

    Defines what operations an agent is allowed to perform
    within a specific workspace, providing fine-grained
    access control for security and isolation.
    """

    can_read_files: bool = Field(
        default=True,
        description="Whether the agent can read files in the workspace"
    )
    can_write_files: bool = Field(
        default=True,
        description="Whether the agent can write/modify files"
    )
    can_delete_files: bool = Field(
        default=False,
        description="Whether the agent can delete files"
    )
    can_execute_commands: bool = Field(
        default=False,
        description="Whether the agent can execute system commands"
    )
    can_access_internet: bool = Field(
        default=True,
        description="Whether the agent can access internet resources"
    )
    can_access_database: bool = Field(
        default=True,
        description="Whether the agent can read/write database records"
    )
    allowed_file_extensions: Optional[List[str]] = Field(
        default=None,
        description="List of allowed file extensions (None = all allowed)"
    )
    max_file_size_mb: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum file size in MB that agent can create"
    )
    max_files_per_day: int = Field(
        default=1000,
        ge=1,
        le=10000,
        description="Maximum number of files agent can create per day"
    )


class SearchKeyConfig(BaseModel):
    """Search engine API key configuration.

    Manages API keys and settings for various search providers
    used by the internet search tool. Provides secure storage
    and rotation capabilities for search API credentials.
    """

    provider: SearchProvider = Field(
        description="Search provider for this configuration"
    )
    api_key: Optional[str] = Field(
        default=None,
        description="API key for the search provider (encrypted)"
    )
    endpoint_url: Optional[str] = Field(
        default=None,
        description="Custom endpoint URL for the search provider"
    )
    rate_limit_per_hour: int = Field(
        default=100,
        ge=1,
        le=10000,
        description="Maximum searches per hour for this key"
    )
    enabled: bool = Field(
        default=True,
        description="Whether this search configuration is active"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="When this configuration was created"
    )
    last_used_at: Optional[datetime] = Field(
        default=None,
        description="When this configuration was last used"
    )
    usage_count: int = Field(
        default=0,
        ge=0,
        description="Total number of searches performed with this key"
    )


class WorkspaceConfig(BaseModel):
    """Main workspace configuration model.

    Defines the complete configuration for an agent workspace
    including file system paths, permissions, search settings,
    and runtime constraints.
    """

    workspace_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Unique identifier for the workspace"
    )
    workspace_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Human-readable name for the workspace"
    )
    workspace_type: WorkspaceType = Field(
        default=WorkspaceType.DEVELOPMENT,
        description="Type of workspace (development, testing, etc.)"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Description of the workspace purpose"
    )
    base_path: str = Field(
        ...,
        description="Base file system path for the workspace"
    )
    allowed_agents: List[str] = Field(
        default_factory=list,
        description="List of agent IDs allowed to access this workspace"
    )
    permissions: WorkspacePermissions = Field(
        default_factory=WorkspacePermissions,
        description="Default permissions for agents in this workspace"
    )
    search_configs: List[SearchKeyConfig] = Field(
        default_factory=list,
        description="Search provider configurations for this workspace"
    )
    environment_variables: Dict[str, str] = Field(
        default_factory=dict,
        description="Environment variables available in the workspace"
    )
    max_concurrent_operations: int = Field(
        default=5,
        ge=1,
        le=50,
        description="Maximum concurrent operations allowed"
    )
    storage_quota_gb: int = Field(
        default=1,
        ge=1,
        le=100,
        description="Storage quota for the workspace in GB"
    )
    auto_cleanup_days: int = Field(
        default=30,
        ge=1,
        le=365,
        description="Days after which temporary files are cleaned up"
    )
    enabled: bool = Field(
        default=True,
        description="Whether the workspace is active"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the workspace was created"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the workspace was last updated"
    )
    last_accessed_at: Optional[datetime] = Field(
        default=None,
        description="When the workspace was last accessed"
    )

    @validator('workspace_id')
    def validate_workspace_id(cls, v):
        """Validate workspace ID format."""
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Workspace ID must contain only alphanumeric characters, hyphens, and underscores")
        return v

    @validator('base_path')
    def validate_base_path(cls, v):
        """Validate base path format."""
        if not v.startswith('/'):
            raise ValueError("Base path must be an absolute path")
        if '..' in v:
            raise ValueError("Base path cannot contain parent directory references")
        return v

    @validator('allowed_agents')
    def validate_allowed_agents(cls, v):
        """Validate agent ID list."""
        if len(v) > 100:
            raise ValueError("Maximum 100 agents allowed per workspace")
        for agent_id in v:
            if not agent_id or len(agent_id) > 255:
                raise ValueError("Agent ID must be 1-255 characters")
        return v


class WorkspaceStatus(BaseModel):
    """Runtime status information for a workspace.

    Provides real-time information about workspace usage,
    performance, and health for monitoring and debugging.
    """

    workspace_id: str = Field(
        description="Workspace identifier"
    )
    status: str = Field(
        description="Current status (active, idle, error, maintenance)"
    )
    active_agents: int = Field(
        ge=0,
        description="Number of agents currently using the workspace"
    )
    storage_used_mb: float = Field(
        ge=0,
        description="Current storage usage in MB"
    )
    storage_quota_mb: float = Field(
        ge=0,
        description="Storage quota in MB"
    )
    file_count: int = Field(
        ge=0,
        description="Total number of files in the workspace"
    )
    operations_today: int = Field(
        ge=0,
        description="Number of operations performed today"
    )
    last_operation_at: Optional[datetime] = Field(
        default=None,
        description="Timestamp of the last operation"
    )
    health_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Health score from 0.0 (critical) to 1.0 (excellent)"
    )
    error_count_24h: int = Field(
        ge=0,
        description="Number of errors in the last 24 hours"
    )
    performance_metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Performance metrics and statistics"
    )


class WorkspaceCreateRequest(BaseModel):
    """Request model for creating a new workspace."""

    workspace_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Human-readable name for the workspace"
    )
    workspace_type: WorkspaceType = Field(
        default=WorkspaceType.DEVELOPMENT,
        description="Type of workspace to create"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Description of the workspace purpose"
    )
    base_path: Optional[str] = Field(
        default=None,
        description="Custom base path (auto-generated if not provided)"
    )
    permissions: Optional[WorkspacePermissions] = Field(
        default=None,
        description="Custom permissions (defaults applied if not provided)"
    )


class WorkspaceUpdateRequest(BaseModel):
    """Request model for updating an existing workspace."""

    workspace_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="New name for the workspace"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="New description for the workspace"
    )
    permissions: Optional[WorkspacePermissions] = Field(
        default=None,
        description="Updated permissions"
    )
    allowed_agents: Optional[List[str]] = Field(
        default=None,
        description="Updated list of allowed agents"
    )
    enabled: Optional[bool] = Field(
        default=None,
        description="Whether to enable/disable the workspace"
    )


class SearchKeyCreateRequest(BaseModel):
    """Request model for adding a new search key configuration."""

    provider: SearchProvider = Field(
        description="Search provider for this configuration"
    )
    api_key: str = Field(
        ...,
        min_length=1,
        description="API key for the search provider"
    )
    endpoint_url: Optional[str] = Field(
        default=None,
        description="Custom endpoint URL"
    )
    rate_limit_per_hour: int = Field(
        default=100,
        ge=1,
        le=10000,
        description="Rate limit for this key"
    )


class SearchKeyUpdateRequest(BaseModel):
    """Request model for updating search key configuration."""

    api_key: Optional[str] = Field(
        default=None,
        description="New API key"
    )
    endpoint_url: Optional[str] = Field(
        default=None,
        description="New endpoint URL"
    )
    rate_limit_per_hour: Optional[int] = Field(
        default=None,
        ge=1,
        le=10000,
        description="New rate limit"
    )
    enabled: Optional[bool] = Field(
        default=None,
        description="Whether to enable/disable this configuration"
    )