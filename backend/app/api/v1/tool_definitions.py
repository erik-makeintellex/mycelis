"""
Tool Definitions REST API endpoints.

FastAPI routes for managing tool definitions that can be assigned to agent personas.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.logging import get_logger
from app.models.agent import ToolDefinition
from app.schemas.agent import (
    CreateToolDefinitionRequest,
    ToolDefinitionResponse,
    ToolDefinitionListResponse,
    ErrorResponse
)

logger = get_logger(__name__)
router = APIRouter(prefix="/tool-definitions", tags=["Tools"])


@router.get(
    "",
    response_model=ToolDefinitionListResponse,
    summary="List Available Tools",
    description="Retrieve all available tools that can be assigned to agent personas"
)
async def list_tool_definitions(
    category: Optional[str] = Query(default=None, description="Filter by tool category"),
    is_enabled: Optional[bool] = Query(default=None, description="Filter by enabled status"),
    session: AsyncSession = Depends(get_session)
) -> ToolDefinitionListResponse:
    """List all available tool definitions."""
    try:
        # Build query with filters
        query = select(ToolDefinition)
        
        if category:
            query = query.where(ToolDefinition.category == category)
        
        if is_enabled is not None:
            query = query.where(ToolDefinition.is_enabled == is_enabled)
        
        # Order by name for consistent results
        query = query.order_by(ToolDefinition.name)
        
        result = await session.execute(query)
        tools = result.scalars().all()
        
        return ToolDefinitionListResponse(
            tools=[ToolDefinitionResponse.from_orm(tool) for tool in tools]
        )
        
    except Exception as e:
        logger.error("list_tools_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to list tools").dict()
        )


@router.post(
    "",
    response_model=ToolDefinitionResponse,
    status_code=201,
    summary="Create Tool Definition",
    description="Create a new tool definition (admin only)"
)
async def create_tool_definition(
    request: CreateToolDefinitionRequest,
    session: AsyncSession = Depends(get_session),
    # TODO: Add admin authentication dependency
) -> ToolDefinitionResponse:
    """Create a new tool definition."""
    try:
        # Check if tool ID already exists
        existing = await session.execute(
            select(ToolDefinition).where(ToolDefinition.tool_id == request.tool_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=409,
                detail=ErrorResponse.create("conflict", f"Tool with ID '{request.tool_id}' already exists").dict()
            )
        
        # Create tool definition
        tool = ToolDefinition(
            tool_id=request.tool_id,
            name=request.name,
            description=request.description,
            tool_type=request.tool_type,
            implementation=request.implementation,
            parameters_schema=request.parameters_schema or {},
            category=request.category,
            required_credentials=request.required_credentials or [],
            requires_approval=request.requires_approval
        )
        
        session.add(tool)
        await session.commit()
        await session.refresh(tool)
        
        logger.info("tool_created", tool_id=tool.tool_id, name=tool.name)
        
        return ToolDefinitionResponse.from_orm(tool)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("create_tool_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to create tool").dict()
        )


@router.get(
    "/{tool_id}",
    response_model=ToolDefinitionResponse,
    summary="Get Tool Definition",
    description="Retrieve detailed information about a specific tool definition"
)
async def get_tool_definition(
    tool_id: str,
    session: AsyncSession = Depends(get_session)
) -> ToolDefinitionResponse:
    """Get a specific tool definition by ID."""
    try:
        result = await session.execute(
            select(ToolDefinition).where(ToolDefinition.tool_id == tool_id)
        )
        tool = result.scalar_one_or_none()
        
        if not tool:
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse.create("not_found", "Tool definition not found").dict()
            )
        
        return ToolDefinitionResponse.from_orm(tool)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_tool_failed", tool_id=tool_id, error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to retrieve tool").dict()
        )