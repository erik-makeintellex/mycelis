"""
Task Schema Definitions for MCP Architecture.

Pydantic models for task creation, updates, and responses
in the event-driven NATS architecture.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    task_type: str = Field(..., description="Type of task (e.g., 'executive_brief')")
    priority: str = Field("medium", description="Task priority (low, medium, high)")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Task-specific parameters")


class TaskUpdate(BaseModel):
    """Schema for updating an existing task."""
    title: Optional[str] = Field(None, description="Updated task title")
    description: Optional[str] = Field(None, description="Updated task description")
    status: Optional[str] = Field(None, description="Updated task status")
    priority: Optional[str] = Field(None, description="Updated task priority")
    progress_percentage: Optional[int] = Field(None, ge=0, le=100, description="Progress percentage")
    current_step: Optional[str] = Field(None, description="Current execution step")
    error_message: Optional[str] = Field(None, description="Error message if failed")


class TaskResponse(BaseModel):
    """Schema for task response."""
    task_id: UUID
    title: str
    description: Optional[str]
    task_type: str
    status: str
    priority: str
    progress_percentage: int
    current_step: Optional[str]
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    team_id: Optional[UUID]
    assigned_team_name: Optional[str]
    error_message: Optional[str]


class ContextResponse(BaseModel):
    """Schema for context response."""
    task_id: UUID
    context_data: Dict[str, Any]
    version: int
    last_updated_by: Optional[str]
    created_at: datetime
    updated_at: datetime


class TeamDeploymentRequest(BaseModel):
    """Schema for deploying a team with a task."""
    # Task information
    task_title: str = Field(..., description="Title for the task")
    task_description: Optional[str] = Field(None, description="Description of what the task should accomplish")
    task_type: str = Field("executive_brief", description="Type of task to execute")
    
    # Team configuration
    team_name: str = Field(..., description="Name for the team")
    team_type: str = Field("executive_briefing", description="Type of team to deploy")
    ai_provider: str = Field("ollama", description="AI provider to use")
    model_name: Optional[str] = Field(None, description="Specific model to use")
    
    # Agent configuration
    agents: List[Dict[str, Any]] = Field(
        default_factory=lambda: [
            {"type": "researcher", "role": "primary_research"},
            {"type": "writer", "role": "content_generation"}
        ],
        description="List of agents in execution order"
    )
    
    # Additional parameters
    parameters: Optional[Dict[str, Any]] = Field(None, description="Additional task parameters")


class TeamDeploymentResponse(BaseModel):
    """Schema for team deployment response."""
    task_id: UUID
    team_id: Optional[UUID]
    message: str
    status: str
    created_at: datetime
    websocket_url: str = Field(..., description="WebSocket URL for real-time updates")


class TaskListResponse(BaseModel):
    """Schema for task list response."""
    tasks: List[TaskResponse]
    total: int
    page: int
    page_size: int