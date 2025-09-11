"""
AI Team Management Endpoints for MYCELIS Platform - Event-Driven Architecture.

Provides REST API endpoints for deploying AI Teams in an event-driven architecture.
The API creates database records and publishes NATS events to initiate agent processing.
"""

import time
import uuid
from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, status, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.core.logging import get_logger
from app.models.task import Task, TaskContext, Team
from app.schemas.task import (
    TeamDeploymentRequest, 
    TeamDeploymentResponse, 
    TaskResponse,
    TaskListResponse,
    ContextResponse
)
from app.services.event_publisher import event_publisher

logger = get_logger(__name__)
router = APIRouter()


class TeamStatus(BaseModel):
    """Model for team status information."""
    team_id: UUID
    name: str
    team_type: str
    status: str  # "deploying", "ready", "working", "error", "stopped"
    created_at: float
    updated_at: float
    agents_count: int
    configuration: dict
    current_task: Optional[str] = None
    error_message: Optional[str] = None


class TeamResponse(BaseModel):
    """Response model for team operations."""
    team_id: UUID
    message: str
    status: str
    created_at: float


class TeamListResponse(BaseModel):
    """Response model for listing teams."""
    teams: List[TeamStatus]
    total: int
    page: int
    page_size: int


# API Endpoints
@router.post("/deploy", response_model=TeamDeploymentResponse, status_code=status.HTTP_201_CREATED)
async def deploy_team(
    request: TeamDeploymentRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    Deploy a new AI team with event-driven architecture.
    
    Creates database records and publishes NATS events to initiate
    the MCP workflow. Returns immediately with task details and
    WebSocket URL for real-time updates.
    
    Args:
        request: Team deployment configuration
        session: Database session
        
    Returns:
        TeamDeploymentResponse with task_id and WebSocket URL
        
    Raises:
        HTTPException: If deployment fails or invalid configuration
    """
    logger.info(
        "team_deployment_requested",
        team_type=request.team_type,
        team_name=request.team_name,
        task_type=request.task_type,
        ai_provider=request.ai_provider
    )
    
    try:
        # Generate unique IDs
        task_id = uuid.uuid4()
        team_id = uuid.uuid4()
        
        # Create initial MCP Context
        initial_context = {
            "task_metadata": {
                "task_id": str(task_id),
                "task_type": request.task_type,
                "created_at": datetime.utcnow().isoformat(),
                "user_request": request.task_description or request.task_title,
                "parameters": request.parameters or {}
            },
            "team_composition": request.agents,
            "execution_state": {
                "current_agent": None,
                "current_step": "initializing",
                "completion_status": "pending",
                "agent_sequence": [agent["type"] for agent in request.agents]
            },
            "agent_messages": [],
            "tool_outputs": {},
            "intermediate_results": {},
            "outputs": {},
            "error_log": []
        }
        
        # Create Team record
        team = Team(
            team_id=team_id,
            name=request.team_name,
            team_type=request.team_type,
            status="deploying",
            configuration={
                "ai_provider": request.ai_provider,
                "model_name": request.model_name,
                "agents": request.agents,
                "ollama_url": request.parameters.get("ollama_url") if request.parameters else None
            }
        )
        session.add(team)
        
        # Create Task record
        task = Task(
            task_id=task_id,
            title=request.task_title,
            description=request.task_description,
            task_type=request.task_type,
            status="initializing",
            team_id=team_id,
            assigned_team_name=request.team_name,
            parameters=request.parameters or {},
            task_metadata={"team_config": request.agents}
        )
        session.add(task)
        
        # Create TaskContext record
        task_context = TaskContext(
            task_id=task_id,
            context_data=initial_context,
            version=1,
            last_updated_by="api_deployment"
        )
        session.add(task_context)
        
        # Commit to database first
        await session.commit()
        
        # Publish task start event to NATS
        await event_publisher.publish_task_start(str(task_id), initial_context)
        
        # Publish first agent processing event
        if request.agents:
            first_agent = request.agents[0]["type"]
            await event_publisher.publish_agent_process(
                str(task_id), 
                first_agent, 
                initial_context
            )
        
        logger.info(
            "team_deployment_initiated",
            task_id=str(task_id),
            team_id=str(team_id),
            team_name=request.team_name,
            first_agent=request.agents[0]["type"] if request.agents else None
        )
        
        # Return response with WebSocket URL for real-time updates
        return TeamDeploymentResponse(
            task_id=task_id,
            team_id=team_id,
            message=f"Team '{request.team_name}' deployment initiated successfully",
            status="initializing",
            created_at=datetime.utcnow(),
            websocket_url=f"ws://localhost:9000/ws/tasks/{task_id}"
        )
        
    except Exception as e:
        await session.rollback()
        logger.error(
            "team_deployment_failed",
            error=str(e),
            error_type=type(e).__name__,
            team_type=request.team_type
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to deploy team: {str(e)}"
        )


@router.get("/{team_id}/status", response_model=TeamStatus)
async def get_team_status(team_id: UUID):
    """
    Get the current status of a specific AI team.
    
    Returns detailed information about the team's current state, including
    deployment status, active agents, current tasks, and any error conditions.
    
    Args:
        team_id: UUID of the team to check
        
    Returns:
        TeamStatus with complete team information
        
    Raises:
        HTTPException: If team not found
    """
    logger.debug("team_status_requested", team_id=str(team_id))
    
    try:
        # TODO: Implement actual team status lookup
        # For now, return a stub response
        
        # Simulate team not found for invalid UUIDs (basic validation)
        current_time = time.time()
        
        return TeamStatus(
            team_id=team_id,
            name="Stub Team",
            team_type="executive_briefing",
            status="ready",
            created_at=current_time - 300,  # 5 minutes ago
            updated_at=current_time,
            agents_count=3,
            configuration={"ai_provider": "ollama", "model": "llama2"},
            current_task=None,
            error_message=None
        )
        
    except Exception as e:
        logger.error(
            "team_status_lookup_failed",
            team_id=str(team_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team {team_id} not found"
        )


@router.get("", response_model=TeamListResponse)
async def list_teams(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    team_type_filter: Optional[str] = Query(None, description="Filter by team type")
):
    """
    List all AI teams with optional filtering and pagination.
    
    Returns a paginated list of all teams, optionally filtered by status
    or team type. Useful for management dashboards and monitoring.
    
    Args:
        page: Page number (1-based)
        page_size: Number of items per page (1-100)
        status_filter: Optional status to filter by
        team_type_filter: Optional team type to filter by
        
    Returns:
        TeamListResponse with paginated team list
    """
    logger.debug(
        "team_list_requested",
        page=page,
        page_size=page_size,
        status_filter=status_filter,
        team_type_filter=team_type_filter
    )
    
    try:
        # TODO: Implement actual team listing with database query
        # For now, return stub data
        
        current_time = time.time()
        
        # Create some sample teams for demonstration
        sample_teams = [
            TeamStatus(
                team_id=uuid4(),
                name="Executive Briefing Team Alpha",
                team_type="executive_briefing", 
                status="ready",
                created_at=current_time - 1800,  # 30 minutes ago
                updated_at=current_time - 60,   # 1 minute ago
                agents_count=3,
                configuration={"ai_provider": "ollama", "model": "llama2"},
                current_task=None
            ),
            TeamStatus(
                team_id=uuid4(),
                name="Market Research Team Beta",
                team_type="market_research",
                status="working", 
                created_at=current_time - 3600,  # 1 hour ago
                updated_at=current_time - 30,    # 30 seconds ago
                agents_count=5,
                configuration={"ai_provider": "openai", "model": "gpt-4"},
                current_task="Analyzing Q4 market trends"
            )
        ]
        
        # Apply filters (stub implementation)
        filtered_teams = sample_teams
        if status_filter:
            filtered_teams = [t for t in filtered_teams if t.status == status_filter]
        if team_type_filter:
            filtered_teams = [t for t in filtered_teams if t.team_type == team_type_filter]
        
        # Apply pagination (stub implementation)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_teams = filtered_teams[start_idx:end_idx]
        
        return TeamListResponse(
            teams=paginated_teams,
            total=len(filtered_teams),
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(
            "team_listing_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list teams: {str(e)}"
        )


@router.delete("/{team_id}")
async def delete_team(team_id: UUID):
    """
    Stop and delete an AI team.
    
    Gracefully shuts down all team agents, cancels any running tasks,
    and removes the team from the system. This operation is irreversible.
    
    Args:
        team_id: UUID of the team to delete
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If team not found or deletion fails
    """
    logger.info("team_deletion_requested", team_id=str(team_id))
    
    try:
        # TODO: Implement actual team deletion logic
        # - Stop all running agents
        # - Cancel active tasks  
        # - Clean up resources
        # - Remove from database
        
        logger.info(
            "team_deletion_completed",
            team_id=str(team_id)
        )
        
        return {
            "message": f"Team {team_id} deleted successfully",
            "team_id": str(team_id),
            "deleted_at": time.time()
        }
        
    except Exception as e:
        logger.error(
            "team_deletion_failed",
            team_id=str(team_id),
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete team: {str(e)}"
        )