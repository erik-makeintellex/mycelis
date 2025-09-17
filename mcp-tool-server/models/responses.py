"""
Response Models - Pydantic models for API responses.

This module defines all Pydantic models used for API responses from
the MCP Tool Server. Models ensure consistent response formats,
type safety, and comprehensive metadata for all endpoints.
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class ToolExecutionResponse(BaseModel):
    """Response model for tool execution results.
    
    Standardized response format for tool execution outcomes including
    success/error status, output data, execution metadata, and performance
    information for monitoring and debugging.
    """
    
    execution_id: str = Field(
        ...,
        description="Unique identifier for this execution"
    )
    
    tool_name: str = Field(
        ...,
        description="Name of the executed tool"
    )
    
    status: str = Field(
        ...,
        description="Execution status: success, error, timeout, permission_denied",
        regex="^(success|error|timeout|permission_denied)$"
    )
    
    output: Optional[str] = Field(
        None,
        description="Tool execution output as human-readable string"
    )
    
    error: Optional[str] = Field(
        None,
        description="Error message if execution failed"
    )
    
    execution_time_ms: float = Field(
        ...,
        description="Execution time in milliseconds",
        ge=0
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Execution completion timestamp"
    )
    
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional execution metadata and context"
    )


class ToolListResponse(BaseModel):
    """Response model for listing available tools.
    
    Provides comprehensive information about all available tools
    including counts, names, and detailed metadata for tool discovery
    and documentation purposes.
    """
    
    tools: List[str] = Field(
        ...,
        description="List of available tool names"
    )
    
    count: int = Field(
        ...,
        description="Total number of available tools",
        ge=0
    )
    
    details: Dict[str, Dict[str, Any]] = Field(
        default_factory=dict,
        description="Detailed information for each tool"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response generation timestamp"
    )


class ToolInfoResponse(BaseModel):
    """Response model for detailed tool information.
    
    Comprehensive information about a specific tool including parameters,
    documentation, usage examples, and execution metadata for proper
    tool usage and parameter validation.
    """
    
    name: str = Field(
        ...,
        description="Tool name"
    )
    
    description: str = Field(
        ...,
        description="Tool description and purpose"
    )
    
    parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Tool parameter specifications with types and validation"
    )
    
    examples: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Usage examples with sample inputs and outputs"
    )
    
    security_requirements: List[str] = Field(
        default_factory=list,
        description="Security requirements and restrictions"
    )
    
    performance_notes: Dict[str, Any] = Field(
        default_factory=dict,
        description="Performance characteristics and limitations"
    )
    
    version: str = Field(
        "1.0.0",
        description="Tool version"
    )
    
    last_updated: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last update timestamp"
    )