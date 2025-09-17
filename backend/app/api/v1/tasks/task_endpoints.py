"""
Core Task Management Endpoints for MYCELIS Platform.

Endpoints for basic task operations including creation, status retrieval,
result access, and cancellation. These are the primary task lifecycle
endpoints used by client applications.
"""

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from app.core.logging import get_logger
from .models import TaskCreateRequest, TaskCreateResponse, TaskStatusInfo, TaskResult
from .crud import create_task as create_task_impl, cancel_task as cancel_task_impl
from .status import get_task_status as get_task_status_impl, get_task_result as get_task_result_impl

logger = get_logger(__name__)
router = APIRouter()


@router.post("/", response_model=TaskCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_task(request: TaskCreateRequest):
    """
    Create a new task for AI team execution.

    Creates a new task that will be assigned to an available AI team
    for execution. If no specific team is requested, the system will
    automatically assign the task to the most appropriate available team
    based on task type and team capabilities.

    :param request: Task creation configuration including title, description, and parameters
    :type request: TaskCreateRequest
    :return: Task creation confirmation with ID and initial status
    :rtype: TaskCreateResponse
    :raises HTTPException: HTTP 500 if task creation fails or invalid configuration
    """
    try:
        result = await create_task_impl(request)
        return result

    except Exception as e:
        logger.error(
            "create_task_endpoint_failed",
            error=str(e),
            error_type=type(e).__name__,
            title=request.title,
            task_type=request.task_type
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}"
        )


@router.get("/{task_id}/status", response_model=TaskStatusInfo)
async def get_task_status(task_id: UUID):
    """
    Get detailed status information for a specific task.

    Returns comprehensive information about the task's current state,
    including execution progress, assigned team, current processing step,
    performance metrics, and any available intermediate results.

    :param task_id: UUID of the task to check
    :type task_id: UUID
    :return: Complete task status with execution details
    :rtype: TaskStatusInfo
    :raises HTTPException: HTTP 404 if task not found
    """
    try:
        result = await get_task_status_impl(task_id)
        return result

    except Exception as e:
        logger.error(
            "get_task_status_endpoint_failed",
            task_id=str(task_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found"
        )


@router.get("/{task_id}/result", response_model=TaskResult)
async def get_task_result(task_id: UUID):
    """
    Get the result of a completed task.

    Returns the final output and artifacts produced by the AI team
    upon successful task completion. Only available for tasks in
    COMPLETED status. Includes all generated content, downloadable
    artifacts, and execution metrics.

    :param task_id: UUID of the completed task
    :type task_id: UUID
    :return: Complete task result with content and artifacts
    :rtype: TaskResult
    :raises HTTPException: HTTP 404 if task not found or not completed
    """
    try:
        result = await get_task_result_impl(task_id)
        return result

    except Exception as e:
        logger.error(
            "get_task_result_endpoint_failed",
            task_id=str(task_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task result not found or task not completed: {task_id}"
        )


@router.put("/{task_id}/cancel")
async def cancel_task(task_id: UUID):
    """
    Cancel a running or pending task.

    Attempts to gracefully cancel task execution. Running tasks will
    be stopped at the next safe checkpoint to preserve data integrity,
    and pending tasks will be removed from the execution queue.

    :param task_id: UUID of the task to cancel
    :type task_id: UUID
    :return: Cancellation confirmation with updated status
    :rtype: dict
    :raises HTTPException: HTTP 500 if task cannot be cancelled
    """
    try:
        result = await cancel_task_impl(task_id)
        return result

    except Exception as e:
        logger.error(
            "cancel_task_endpoint_failed",
            task_id=str(task_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel task: {str(e)}"
        )