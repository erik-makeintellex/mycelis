"""
Task Management Data Models for MYCELIS Platform.

Pydantic models and enums for task management API endpoints.
Defines the data structures for task creation, status tracking,
results, and list responses used throughout the task management system.
"""

import time
from typing import List, Optional, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """
    Task execution status enumeration.

    Defines the possible states a task can be in during its lifecycle
    from creation to completion. Used for status tracking and filtering.

    Values:
        PENDING: Task created but not yet started
        RUNNING: Task currently being executed by an AI team
        COMPLETED: Task finished successfully with results
        FAILED: Task execution failed with errors
        CANCELLED: Task was cancelled before completion
    """
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    """
    Task priority levels enumeration.

    Defines priority levels for task scheduling and execution ordering.
    Higher priority tasks may be executed before lower priority ones.

    Values:
        LOW: Non-urgent, can be delayed
        MEDIUM: Standard priority level
        HIGH: Important, should be prioritized
        URGENT: Critical, execute immediately
    """
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskCreateRequest(BaseModel):
    """
    Request model for creating a new task.

    Contains all the information needed to create and configure a new task
    for AI team execution. Includes task description, parameters, and
    execution preferences.

    :param title: Human-readable task title
    :type title: str
    :param description: Detailed task description and requirements
    :type description: str
    :param task_type: Type of task (e.g., 'executive_brief', 'market_analysis')
    :type task_type: str
    :param team_id: Specific team to assign task to (optional)
    :type team_id: Optional[UUID]
    :param priority: Task priority level (default: MEDIUM)
    :type priority: TaskPriority
    :param parameters: Task-specific configuration parameters
    :type parameters: Dict[str, Any]
    :param deadline: Task deadline as Unix timestamp (optional)
    :type deadline: Optional[float]
    :param metadata: Additional task metadata
    :type metadata: Dict[str, Any]
    """
    title: str = Field(..., description="Human-readable task title")
    description: str = Field(..., description="Detailed task description")
    task_type: str = Field(..., description="Type of task (e.g., 'executive_brief', 'market_analysis')")
    team_id: Optional[UUID] = Field(None, description="Specific team to assign task to")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="Task priority level")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Task-specific parameters")
    deadline: Optional[float] = Field(None, description="Task deadline (Unix timestamp)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional task metadata")


class TaskResult(BaseModel):
    """
    Model for task execution results.

    Contains the final output and artifacts produced by AI teams upon
    task completion. Includes metrics and metadata about the execution.

    :param result_type: Type of result (e.g., 'document', 'analysis', 'report')
    :type result_type: str
    :param content: Main result content and data
    :type content: Dict[str, Any]
    :param artifacts: URLs or IDs of generated files and artifacts
    :type artifacts: List[str]
    :param metrics: Execution performance metrics
    :type metrics: Dict[str, float]
    :param created_at: Result creation timestamp
    :type created_at: float
    """
    result_type: str = Field(..., description="Type of result (e.g., 'document', 'analysis', 'report')")
    content: Dict[str, Any] = Field(..., description="Result content")
    artifacts: List[str] = Field(default_factory=list, description="URLs or IDs of generated artifacts")
    metrics: Dict[str, float] = Field(default_factory=dict, description="Execution metrics")
    created_at: float = Field(..., description="Result creation timestamp")


class TaskStatusInfo(BaseModel):
    """
    Detailed task status information.

    Comprehensive status information for a task including execution state,
    progress, assigned resources, and any available results. Used for
    monitoring and displaying task status to users.

    :param task_id: Unique task identifier
    :type task_id: UUID
    :param title: Human-readable task title
    :type title: str
    :param description: Task description
    :type description: str
    :param task_type: Type of task
    :type task_type: str
    :param status: Current execution status
    :type status: TaskStatus
    :param priority: Task priority level
    :type priority: TaskPriority
    :param team_id: Assigned team identifier (optional)
    :type team_id: Optional[UUID]
    :param assigned_team_name: Human-readable team name (optional)
    :type assigned_team_name: Optional[str]
    :param created_at: Task creation timestamp
    :type created_at: float
    :param updated_at: Last update timestamp
    :type updated_at: float
    :param started_at: Execution start timestamp (optional)
    :type started_at: Optional[float]
    :param completed_at: Completion timestamp (optional)
    :type completed_at: Optional[float]
    :param progress_percentage: Completion percentage (0-100)
    :type progress_percentage: float
    :param current_step: Current execution step description (optional)
    :type current_step: Optional[str]
    :param parameters: Task configuration parameters
    :type parameters: Dict[str, Any]
    :param metadata: Additional task metadata
    :type metadata: Dict[str, Any]
    :param error_message: Error description if task failed (optional)
    :type error_message: Optional[str]
    :param result: Task result if completed (optional)
    :type result: Optional[TaskResult]
    """
    task_id: UUID
    title: str
    description: str
    task_type: str
    status: TaskStatus
    priority: TaskPriority
    team_id: Optional[UUID]
    assigned_team_name: Optional[str]
    created_at: float
    updated_at: float
    started_at: Optional[float]
    completed_at: Optional[float]
    progress_percentage: float = Field(0.0, ge=0.0, le=100.0, description="Task completion percentage")
    current_step: Optional[str] = Field(None, description="Current execution step")
    parameters: Dict[str, Any]
    metadata: Dict[str, Any]
    error_message: Optional[str] = None
    result: Optional[TaskResult] = None


class TaskCreateResponse(BaseModel):
    """
    Response model for task creation.

    Contains confirmation details after successful task creation including
    the assigned task ID and initial status information.

    :param task_id: Unique identifier for the created task
    :type task_id: UUID
    :param message: Confirmation message
    :type message: str
    :param status: Initial task status
    :type status: TaskStatus
    :param created_at: Task creation timestamp
    :type created_at: float
    :param estimated_completion: Estimated completion time (optional)
    :type estimated_completion: Optional[float]
    """
    task_id: UUID
    message: str
    status: TaskStatus
    created_at: float
    estimated_completion: Optional[float] = None


class TaskListResponse(BaseModel):
    """
    Response model for listing tasks.

    Contains paginated task list with filtering and sorting information.
    Used by task management interfaces for displaying task collections.

    :param tasks: List of task status information objects
    :type tasks: List[TaskStatusInfo]
    :param total: Total number of tasks matching filters
    :type total: int
    :param page: Current page number
    :type page: int
    :param page_size: Number of items per page
    :type page_size: int
    :param filters_applied: Summary of applied filters
    :type filters_applied: Dict[str, Any]
    """
    tasks: List[TaskStatusInfo]
    total: int
    page: int
    page_size: int
    filters_applied: Dict[str, Any]