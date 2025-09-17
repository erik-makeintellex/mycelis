"""
Task Management Endpoints for MYCELIS Platform.

This module provides a unified import point for the task management system.
The actual implementation is modularized across multiple files for better
maintainability and adherence to the 250-line limit requirement.

Module structure:
- models.py: Pydantic models and enums for task data
- crud.py: Core task creation and lifecycle operations
- status.py: Task status and result retrieval functions
- listing.py: Task listing with filtering and pagination
- endpoints.py: FastAPI route handlers
"""

# Re-export all task management functionality from the modular implementation
from .tasks.endpoints import router
from .tasks.models import (
    TaskStatus, TaskPriority, TaskCreateRequest, TaskResult,
    TaskStatusInfo, TaskCreateResponse, TaskListResponse
)
from .tasks.crud import create_task, cancel_task
from .tasks.status import get_task_status, get_task_result
from .tasks.listing import list_tasks

# Maintain backward compatibility with existing imports
__all__ = [
    "router",
    "TaskStatus",
    "TaskPriority",
    "TaskCreateRequest",
    "TaskResult",
    "TaskStatusInfo",
    "TaskCreateResponse",
    "TaskListResponse",
    "create_task",
    "cancel_task",
    "get_task_status",
    "get_task_result",
    "list_tasks",
]