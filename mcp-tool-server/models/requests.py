"""
Request Models - Pydantic models for incoming API requests.

This module defines all Pydantic models used for validating incoming
requests to the MCP Tool Server. Models ensure type safety, parameter
validation, and consistent API contracts for all endpoints.
"""

from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, validator


class ToolExecutionRequest(BaseModel):
    """Request model for tool execution API endpoint.
    
    Defines the structure and validation for tool execution requests
    from agents or the main backend service. Includes comprehensive
    parameter validation and security context information.
    """
    
    agent_id: str = Field(
        ..., 
        description="Unique identifier of the requesting agent",
        min_length=1,
        max_length=255
    )
    
    session_id: str = Field(
        ...,
        description="Session identifier for execution tracking",
        min_length=1,
        max_length=255
    )
    
    tool_name: str = Field(
        ...,
        description="Name of the tool to execute",
        min_length=1,
        max_length=100
    )
    
    parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Tool execution parameters as key-value pairs"
    )
    
    user_id: Optional[str] = Field(
        None,
        description="Optional user context for permission validation",
        max_length=255
    )
    
    execution_timeout: Optional[int] = Field(
        None,
        description="Optional timeout override in seconds",
        ge=1,
        le=300
    )
    
    @validator('tool_name')
    def validate_tool_name(cls, v):
        """Validate tool name format and characters."""
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Tool name must contain only alphanumeric characters, hyphens, and underscores")
        return v.lower()
    
    @validator('parameters')
    def validate_parameters(cls, v):
        """Validate parameters are JSON serializable."""
        try:
            import json
            json.dumps(v)
        except (TypeError, ValueError):
            raise ValueError("Parameters must be JSON serializable")
        return v


class HealthCheckResponse(BaseModel):
    """Response model for health check endpoint.
    
    Provides comprehensive health status information for monitoring
    and load balancing decisions. Includes service metadata and
    component health details.
    """
    
    status: str = Field(
        ...,
        description="Overall service health status",
        regex="^(healthy|degraded|unhealthy)$"
    )
    
    service: str = Field(
        ...,
        description="Service name identifier"
    )
    
    version: str = Field(
        ...,
        description="Service version"
    )
    
    environment: str = Field(
        ...,
        description="Deployment environment"
    )
    
    available_tools: int = Field(
        ...,
        description="Number of available tools",
        ge=0
    )
    
    uptime_seconds: float = Field(
        ...,
        description="Service uptime in seconds",
        ge=0
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Health check timestamp"
    )
    
    details: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional health check details"
    )