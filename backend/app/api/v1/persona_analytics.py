"""
Agent Persona Analytics API endpoints.

FastAPI routes for persona execution history and performance analytics.
"""

import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.logging import get_logger
from app.libs.agent_persona_service import AgentPersonaService
from app.schemas.agent import (
    PersonaExecutionHistoryResponse,
    AgentExecutionResponse,
    PersonaPerformanceSummary,
    ErrorResponse
)

logger = get_logger(__name__)
router = APIRouter(prefix="/agent-personas", tags=["Agent Personas"])


@router.get(
    "/{persona_id}/executions",
    response_model=PersonaExecutionHistoryResponse,
    summary="Get Persona Execution History",
    description="Retrieve execution history and performance metrics for a specific agent persona"
)
async def get_persona_execution_history(
    persona_id: uuid.UUID,
    limit: int = Query(default=20, ge=1, le=100, description="Maximum number of executions to return"),
    offset: int = Query(default=0, ge=0, description="Number of executions to skip for pagination"),
    status: Optional[str] = Query(
        default=None, 
        pattern="^(pending|running|completed|failed)$",
        description="Filter by execution status"
    ),
    date_from: Optional[date] = Query(default=None, description="Filter executions from this date (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(default=None, description="Filter executions to this date (YYYY-MM-DD)"),
    session: AsyncSession = Depends(get_session)
) -> PersonaExecutionHistoryResponse:
    """Get execution history and performance summary for a persona."""
    try:
        # Get execution history
        executions, total = await AgentPersonaService.get_persona_executions(
            session=session,
            persona_id=persona_id,
            limit=limit,
            offset=offset,
            status=status,
            date_from=date_from,
            date_to=date_to
        )
        
        # Get performance summary for the same date range
        performance_summary = await AgentPersonaService.get_persona_performance(
            session=session,
            persona_id=persona_id,
            date_from=date_from,
            date_to=date_to
        )
        
        return PersonaExecutionHistoryResponse(
            executions=[AgentExecutionResponse.from_orm(e) for e in executions],
            total=total,
            performance_summary=performance_summary
        )
        
    except ValueError as e:
        if "not found" in str(e):
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse.create("not_found", str(e)).dict()
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse.create("validation_error", str(e)).dict()
            )
    except Exception as e:
        logger.error(
            "get_persona_executions_failed",
            persona_id=str(persona_id),
            error=str(e)
        )
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to retrieve execution history").dict()
        )


@router.get(
    "/{persona_id}/performance",
    response_model=PersonaPerformanceSummary,
    summary="Get Persona Performance Summary",
    description="Get performance metrics and analytics for a specific agent persona"
)
async def get_persona_performance_summary(
    persona_id: uuid.UUID,
    date_from: Optional[date] = Query(default=None, description="Start date for performance analysis"),
    date_to: Optional[date] = Query(default=None, description="End date for performance analysis"),
    session: AsyncSession = Depends(get_session)
) -> PersonaPerformanceSummary:
    """Get performance summary for a persona."""
    try:
        performance_summary = await AgentPersonaService.get_persona_performance(
            session=session,
            persona_id=persona_id,
            date_from=date_from,
            date_to=date_to
        )
        
        return performance_summary
        
    except ValueError as e:
        if "not found" in str(e):
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse.create("not_found", str(e)).dict()
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse.create("validation_error", str(e)).dict()
            )
    except Exception as e:
        logger.error(
            "get_persona_performance_failed",
            persona_id=str(persona_id),
            error=str(e)
        )
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to retrieve performance summary").dict()
        )