"""
Task Management Endpoints for MYCELIS Platform.

Provides REST API endpoints for creating, monitoring, and managing tasks
that are executed by AI Teams. Tasks represent specific business objectives
that teams work on collaboratively.
"""

import time
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from enum import Enum

from fastapi import APIRouter, HTTPException, status, Query, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.core.logging import get_logger
from app.models.task import TaskContext
from app.schemas.task import ContextResponse

logger = get_logger(__name__)
router = APIRouter()


# Enums
class TaskStatus(str, Enum):
    """Task execution status."""
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    """Task priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


# Pydantic Models
class TaskCreateRequest(BaseModel):
    """Request model for creating a new task."""
    title: str = Field(..., description="Human-readable task title")
    description: str = Field(..., description="Detailed task description")
    task_type: str = Field(..., description="Type of task (e.g., 'executive_brief', 'market_analysis')")
    team_id: Optional[UUID] = Field(None, description="Specific team to assign task to")
    priority: TaskPriority = Field(TaskPriority.MEDIUM, description="Task priority level")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Task-specific parameters")
    deadline: Optional[float] = Field(None, description="Task deadline (Unix timestamp)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional task metadata")


class TaskResult(BaseModel):
    """Model for task execution results."""
    result_type: str = Field(..., description="Type of result (e.g., 'document', 'analysis', 'report')")
    content: Dict[str, Any] = Field(..., description="Result content")
    artifacts: List[str] = Field(default_factory=list, description="URLs or IDs of generated artifacts")
    metrics: Dict[str, float] = Field(default_factory=dict, description="Execution metrics")
    created_at: float = Field(..., description="Result creation timestamp")


class TaskStatusInfo(BaseModel):
    """Detailed task status information."""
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
    """Response model for task creation."""
    task_id: UUID
    message: str
    status: TaskStatus
    created_at: float
    estimated_completion: Optional[float] = None


class TaskListResponse(BaseModel):
    """Response model for listing tasks."""
    tasks: List[TaskStatusInfo]
    total: int
    page: int
    page_size: int
    filters_applied: Dict[str, Any]


# API Endpoints
@router.post("", response_model=TaskCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_task(request: TaskCreateRequest):
    """
    Create a new task for AI team execution.
    
    Creates a new task that will be assigned to an available AI team
    for execution. If no specific team is requested, the system will
    automatically assign the task to the most appropriate available team.
    
    Args:
        request: Task creation configuration
        
    Returns:
        TaskCreateResponse with task_id and initial status
        
    Raises:
        HTTPException: If task creation fails or invalid configuration
    """
    logger.info(
        "task_creation_requested",
        title=request.title,
        task_type=request.task_type,
        priority=request.priority,
        team_id=str(request.team_id) if request.team_id else None
    )
    
    try:
        # Generate unique task ID
        task_id = uuid4()
        current_time = time.time()
        
        # TODO: Implement actual task creation logic:
        # - Validate task parameters
        # - Find appropriate team (if not specified)
        # - Queue task for execution
        # - Initialize task tracking
        
        # Estimate completion time (stub implementation)
        estimated_completion = current_time + 300  # 5 minutes from now
        
        logger.info(
            "task_creation_completed",
            task_id=str(task_id),
            title=request.title,
            task_type=request.task_type,
            estimated_completion=estimated_completion
        )
        
        return TaskCreateResponse(
            task_id=task_id,
            message=f"Task '{request.title}' created successfully",
            status=TaskStatus.PENDING,
            created_at=current_time,
            estimated_completion=estimated_completion
        )
        
    except Exception as e:
        logger.error(
            "task_creation_failed",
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
    including execution progress, assigned team, current step, and
    any available results.
    
    Args:
        task_id: UUID of the task to check
        
    Returns:
        TaskStatusInfo with complete task details
        
    Raises:
        HTTPException: If task not found
    """
    logger.debug("task_status_requested", task_id=str(task_id))
    
    try:
        # TODO: Implement actual task status lookup from database
        # For now, return stub data
        
        current_time = time.time()
        
        # Simulate different task states based on task_id for demo
        task_created = current_time - 600  # 10 minutes ago
        task_started = current_time - 300   # 5 minutes ago
        
        return TaskStatusInfo(
            task_id=task_id,
            title="Executive Brief - Q4 Performance Analysis",
            description="Generate comprehensive executive briefing on Q4 performance metrics and strategic recommendations",
            task_type="executive_brief",
            status=TaskStatus.RUNNING,
            priority=TaskPriority.HIGH,
            team_id=uuid4(),
            assigned_team_name="Executive Briefing Team Alpha",
            created_at=task_created,
            updated_at=current_time - 30,  # 30 seconds ago
            started_at=task_started,
            completed_at=None,
            progress_percentage=65.0,
            current_step="Analyzing financial data and market trends",
            parameters={
                "company_name": "MYCELIS Corp",
                "analysis_period": "Q4 2024",
                "include_competitors": True,
                "output_format": "executive_summary"
            },
            metadata={
                "requester": "CEO",
                "department": "executive",
                "urgency": "high"
            },
            error_message=None,
            result=None  # Will be populated when task completes
        )
        
    except Exception as e:
        logger.error(
            "task_status_lookup_failed",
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
    upon task completion. Only available for tasks in COMPLETED status.
    
    Args:
        task_id: UUID of the completed task
        
    Returns:
        TaskResult with complete task output
        
    Raises:
        HTTPException: If task not found or not completed
    """
    logger.debug("task_result_requested", task_id=str(task_id))
    
    try:
        # TODO: Implement actual result lookup
        # - Check task exists and is completed
        # - Retrieve result data from storage
        # - Return formatted result
        
        # For now, return stub result data
        return TaskResult(
            result_type="executive_summary",
            content={
                "title": "Q4 2024 Executive Brief - MYCELIS Corp",
                "summary": "Strong performance in Q4 with 15% revenue growth...",
                "key_metrics": {
                    "revenue_growth": 15.2,
                    "profit_margin": 23.8,
                    "market_share": 12.4
                },
                "recommendations": [
                    "Increase R&D investment by 20% in Q1 2025",
                    "Expand into European markets",
                    "Strengthen AI capabilities team"
                ],
                "risks": [
                    "Market saturation in core segments",
                    "Increased competition from startups"
                ]
            },
            artifacts=[
                "https://storage.mycelis.com/reports/exec-brief-q4-2024.pdf",
                "https://storage.mycelis.com/charts/q4-metrics-dashboard.png"
            ],
            metrics={
                "processing_time_seconds": 284.5,
                "data_sources_analyzed": 15,
                "confidence_score": 0.92
            },
            created_at=time.time() - 120  # 2 minutes ago
        )
        
    except Exception as e:
        logger.error(
            "task_result_lookup_failed",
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
    be stopped at the next safe checkpoint, and pending tasks will
    be removed from the queue.
    
    Args:
        task_id: UUID of the task to cancel
        
    Returns:
        Cancellation confirmation
        
    Raises:
        HTTPException: If task not found or cannot be cancelled
    """
    logger.info("task_cancellation_requested", task_id=str(task_id))
    
    try:
        # TODO: Implement actual task cancellation:
        # - Check task exists and can be cancelled
        # - Signal team to stop execution
        # - Update task status
        # - Clean up resources
        
        current_time = time.time()
        
        logger.info(
            "task_cancellation_completed",
            task_id=str(task_id),
            cancelled_at=current_time
        )
        
        return {
            "message": f"Task {task_id} cancelled successfully",
            "task_id": str(task_id),
            "status": TaskStatus.CANCELLED,
            "cancelled_at": current_time
        }
        
    except Exception as e:
        logger.error(
            "task_cancellation_failed",
            task_id=str(task_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel task: {str(e)}"
        )


@router.get("/{task_id}/context", response_model=ContextResponse)
async def get_task_context(
    task_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    Get the current MCP context for a task.
    
    Returns the complete context object containing execution state,
    agent messages, tool outputs, and intermediate results.
    
    Args:
        task_id: UUID of the task
        session: Database session
        
    Returns:
        ContextResponse with complete context data
        
    Raises:
        HTTPException: If task context not found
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


@router.get("", response_model=TaskListResponse)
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
    options. Useful for task management dashboards and monitoring.
    
    Args:
        page: Page number (1-based)
        page_size: Number of items per page
        status_filter: Optional status filter
        priority_filter: Optional priority filter
        task_type_filter: Optional task type filter
        team_id_filter: Optional team filter
        sort_by: Field to sort by
        sort_order: Sort direction
        
    Returns:
        TaskListResponse with paginated and filtered task list
    """
    logger.debug(
        "task_list_requested",
        page=page,
        page_size=page_size,
        filters={
            "status": status_filter,
            "priority": priority_filter,
            "task_type": task_type_filter,
            "team_id": str(team_id_filter) if team_id_filter else None
        },
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    try:
        # TODO: Implement actual database query with filters and pagination
        # For now, return stub data
        
        current_time = time.time()
        
        # Generate sample tasks for demonstration
        sample_tasks = [
            TaskStatusInfo(
                task_id=uuid4(),
                title="Executive Brief - Q4 Performance Analysis",
                description="Generate comprehensive executive briefing on Q4 performance",
                task_type="executive_brief",
                status=TaskStatus.COMPLETED,
                priority=TaskPriority.HIGH,
                team_id=uuid4(),
                assigned_team_name="Executive Briefing Team Alpha",
                created_at=current_time - 3600,
                updated_at=current_time - 300,
                started_at=current_time - 3000,
                completed_at=current_time - 300,
                progress_percentage=100.0,
                current_step="Completed",
                parameters={"company_name": "MYCELIS Corp"},
                metadata={"requester": "CEO"},
                result=TaskResult(
                    result_type="executive_summary",
                    content={"title": "Q4 Executive Brief"},
                    artifacts=[],
                    metrics={"confidence_score": 0.95},
                    created_at=current_time - 300
                )
            ),
            TaskStatusInfo(
                task_id=uuid4(),
                title="Market Research - AI Tools Landscape",
                description="Analyze competitive landscape in AI tools market",
                task_type="market_research",
                status=TaskStatus.RUNNING,
                priority=TaskPriority.MEDIUM,
                team_id=uuid4(),
                assigned_team_name="Market Research Team Beta",
                created_at=current_time - 1800,
                updated_at=current_time - 30,
                started_at=current_time - 900,
                completed_at=None,
                progress_percentage=45.0,
                current_step="Analyzing competitor pricing strategies",
                parameters={"market_segment": "AI_tools"},
                metadata={"department": "strategy"}
            )
        ]
        
        # Apply filters (stub implementation)
        filtered_tasks = sample_tasks
        if status_filter:
            filtered_tasks = [t for t in filtered_tasks if t.status == status_filter]
        if priority_filter:
            filtered_tasks = [t for t in filtered_tasks if t.priority == priority_filter]
        if task_type_filter:
            filtered_tasks = [t for t in filtered_tasks if t.task_type == task_type_filter]
        if team_id_filter:
            filtered_tasks = [t for t in filtered_tasks if t.team_id == team_id_filter]
        
        # Apply sorting (stub implementation)
        if sort_by == "created_at":
            filtered_tasks.sort(key=lambda x: x.created_at, reverse=(sort_order == "desc"))
        elif sort_by == "updated_at":
            filtered_tasks.sort(key=lambda x: x.updated_at, reverse=(sort_order == "desc"))
        elif sort_by == "priority":
            priority_order = {"low": 1, "medium": 2, "high": 3, "urgent": 4}
            filtered_tasks.sort(key=lambda x: priority_order[x.priority], reverse=(sort_order == "desc"))
        
        # Apply pagination (stub implementation)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_tasks = filtered_tasks[start_idx:end_idx]
        
        return TaskListResponse(
            tasks=paginated_tasks,
            total=len(filtered_tasks),
            page=page,
            page_size=page_size,
            filters_applied={
                "status": status_filter,
                "priority": priority_filter,
                "task_type": task_type_filter,
                "team_id": str(team_id_filter) if team_id_filter else None,
                "sort_by": sort_by,
                "sort_order": sort_order
            }
        )
        
    except Exception as e:
        logger.error(
            "task_listing_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks: {str(e)}"
        )