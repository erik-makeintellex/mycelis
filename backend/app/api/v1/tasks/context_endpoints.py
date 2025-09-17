"""
Task Context and Listing Endpoints for MYCELIS Platform.

Endpoints for MCP context retrieval and task listing with filtering
and pagination. These endpoints support monitoring and management
interfaces for task oversight and debugging.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, status, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.core.logging import get_logger
from app.models.task import TaskContext
from app.schemas.task import ContextResponse
from .models import TaskListResponse, TaskStatus, TaskPriority
from .listing import list_tasks as list_tasks_impl

logger = get_logger(__name__)
router = APIRouter()


@router.get("/{task_id}/context", response_model=ContextResponse)
async def get_task_context(
    task_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    Get the current MCP context for a task.

    Returns the complete Model Context Protocol (MCP) context object
    containing detailed execution state, agent messages, tool outputs,
    and intermediate results. Useful for debugging and monitoring
    the internal execution process.

    :param task_id: UUID of the task
    :type task_id: UUID
    :param session: Database session dependency
    :type session: AsyncSession
    :return: Complete MCP context data
    :rtype: ContextResponse
    :raises HTTPException: HTTP 404 if task context not found
    """
    logger.debug("task_context_requested", task_id=str(task_id))

    try:
        result = await session.execute(
            select(TaskContext)
            .where(TaskContext.task_id == task_id)
        )
        task_context = result.scalar_one_or_none()

        if not task_context:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task context not found: {task_id}"
            )

        return ContextResponse(
            task_id=task_context.task_id,
            context_data=task_context.context_data,
            version=task_context.version,
            last_updated_by=task_context.last_updated_by,
            created_at=task_context.created_at,
            updated_at=task_context.updated_at
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "task_context_lookup_failed",
            task_id=str(task_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve task context: {str(e)}"
        )


@router.get("/", response_model=TaskListResponse)
async def list_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status_filter: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority_filter: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    task_type_filter: Optional[str] = Query(None, description="Filter by task type"),
    team_id_filter: Optional[UUID] = Query(None, description="Filter by assigned team"),
    sort_by: str = Query("created_at", description="Sort field (created_at, updated_at, priority)"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)")
):
    """
    List tasks with filtering, sorting, and pagination.

    Returns a paginated list of tasks with comprehensive filtering
    options. Supports multiple simultaneous filters and flexible
    sorting. Useful for task management dashboards and monitoring
    interfaces.

    :param page: Page number (1-based indexing)
    :type page: int
    :param page_size: Number of items per page (1-100)
    :type page_size: int
    :param status_filter: Optional status filter
    :type status_filter: Optional[TaskStatus]
    :param priority_filter: Optional priority filter
    :type priority_filter: Optional[TaskPriority]
    :param task_type_filter: Optional task type filter
    :type task_type_filter: Optional[str]
    :param team_id_filter: Optional team filter
    :type team_id_filter: Optional[UUID]
    :param sort_by: Field to sort by
    :type sort_by: str
    :param sort_order: Sort direction (asc, desc)
    :type sort_order: str
    :return: Paginated and filtered task list with metadata
    :rtype: TaskListResponse
    :raises HTTPException: HTTP 500 if listing fails
    """
    try:
        result = await list_tasks_impl(
            page=page,
            page_size=page_size,
            status_filter=status_filter,
            priority_filter=priority_filter,
            task_type_filter=task_type_filter,
            team_id_filter=team_id_filter,
            sort_by=sort_by,
            sort_order=sort_order
        )
        return result

    except Exception as e:
        logger.error(
            "list_tasks_endpoint_failed",
            error=str(e),
            error_type=type(e).__name__,
            page=page,
            page_size=page_size
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks: {str(e)}"
        )