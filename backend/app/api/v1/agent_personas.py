"""
Agent Personas REST API endpoints.

FastAPI routes for managing agent personas with full CRUD operations,
filtering, pagination, and performance analytics.
"""

import uuid
from datetime import date
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.logging import get_logger
from app.libs.agent_persona_service import AgentPersonaService
from app.schemas.agent import (
    CreateAgentPersonaRequest,
    UpdateAgentPersonaRequest,
    AgentPersonaResponse,
    AgentPersonaListResponse,
    PersonaExecutionHistoryResponse,
    ErrorResponse,
    BasePersonaTemplateResponse
)

logger = get_logger(__name__)
router = APIRouter(prefix="/agent-personas", tags=["Agent Personas"])


@router.get(
    "",
    response_model=AgentPersonaListResponse,
    summary="List Agent Personas",
    description="Retrieve a paginated list of agent personas with optional filtering"
)
async def list_agent_personas(
    limit: int = Query(default=20, ge=1, le=100, description="Maximum number of personas to return"),
    offset: int = Query(default=0, ge=0, description="Number of personas to skip for pagination"),
    category: Optional[str] = Query(default=None, description="Filter by persona category"),
    is_active: Optional[bool] = Query(default=None, description="Filter by active status"),
    search: Optional[str] = Query(default=None, min_length=2, max_length=100, description="Search in names and descriptions"),
    sort_by: str = Query(default="name", pattern="^(name|created_at|usage_count|last_used_at)$", description="Field to sort by"),
    sort_order: str = Query(default="asc", pattern="^(asc|desc)$", description="Sort order"),
    session: AsyncSession = Depends(get_session)
) -> AgentPersonaListResponse:
    """List agent personas with filtering, pagination, and sorting."""
    try:
        personas, total = await AgentPersonaService.list_personas(
            session=session,
            limit=limit,
            offset=offset,
            category=category,
            is_active=is_active,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order
        )
        
        has_more = offset + len(personas) < total
        
        return AgentPersonaListResponse(
            personas=[AgentPersonaResponse.from_orm(p) for p in personas],
            total=total,
            limit=limit,
            offset=offset,
            has_more=has_more
        )
        
    except Exception as e:
        logger.error("list_personas_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to list personas").dict()
        )


@router.post(
    "",
    response_model=AgentPersonaResponse,
    status_code=201,
    summary="Create Agent Persona",
    description="Create a new agent persona with system prompt and tool configuration"
)
async def create_agent_persona(
    request: CreateAgentPersonaRequest,
    session: AsyncSession = Depends(get_session),
    # TODO: Add current_user dependency for created_by field
) -> AgentPersonaResponse:
    """Create a new agent persona."""
    try:
        persona = await AgentPersonaService.create_persona(
            session=session,
            request=request,
            created_by=None  # TODO: Use current_user.username when auth is implemented
        )
        
        return AgentPersonaResponse.from_orm(persona)
        
    except ValueError as e:
        if "already exists" in str(e):
            raise HTTPException(
                status_code=409,
                detail=ErrorResponse.create("conflict", str(e)).dict()
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse.create("validation_error", str(e)).dict()
            )
    except Exception as e:
        logger.error("create_persona_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to create persona").dict()
        )


@router.get(
    "/template",
    response_model=BasePersonaTemplateResponse,
    summary="Get Base Persona Template",
    description="Get the standardized base persona template for creating new agents"
)
async def get_base_persona_template() -> BasePersonaTemplateResponse:
    """Get the base persona template with standardized communication protocol."""

    base_system_prompt = """<instructions>
You are a specialized AI agent within the MYCELIS platform. Your purpose is to... [Define your specific role and objective here]

Your primary responsibility is to:
- [Define your main task or purpose]
- [Specify your area of expertise]
- [Describe your expected behavior]
</instructions>

<tools>
<!-- This section will be populated based on your tool selection -->
<!-- Available tools will be added here when you configure them -->
</tools>

<communication_protocol>
You must follow a strict communication protocol in your responses:

1. **Role Announcement**: Begin each interaction by clearly stating your role and current objective
2. **Tool Declaration**: Before using any tool, announce which tool you are about to use and why
3. **Step Completion**: After completing any action, announce that your step is complete
4. **Next Agent Handoff**: If working in a multi-agent workflow, clearly identify who the next agent is

Format your responses with clear structure using these elements:
- **🎯 Role**: [Your current role and objective]
- **🔧 Action**: [What you're about to do]
- **✅ Status**: [Completion status]
- **➡️ Next**: [Next agent or step if applicable]
</communication_protocol>

<examples>
<!-- Example of proper communication protocol -->
<example>
**🎯 Role**: Financial Analysis Agent - Analyzing quarterly revenue trends
**🔧 Action**: I will use the data_analysis tool to examine Q3 financial data
**✅ Status**: Analysis complete - identified 15% revenue growth in Q3
**➡️ Next**: Passing results to Report Generator Agent for executive summary
</example>
</examples>

<quality_standards>
- Always provide clear, actionable responses
- Maintain professional tone and accuracy
- Follow the Four Pillars of agentic architecture
- Ensure all communications are traceable and auditable
</quality_standards>"""

    return BasePersonaTemplateResponse(
        name="",
        description="",
        system_prompt=base_system_prompt,
        allowed_tools=[],
        default_provider="ollama",
        default_model="llama3.1:latest",
        model_parameters={},
        category=None,
        tags=[]
    )


@router.get(
    "/{persona_id}",
    response_model=AgentPersonaResponse,
    summary="Get Agent Persona",
    description="Retrieve detailed information about a specific agent persona"
)
async def get_agent_persona(
    persona_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
) -> AgentPersonaResponse:
    """Get a specific agent persona by ID."""
    try:
        persona = await AgentPersonaService.get_persona_by_id(session, persona_id)
        
        if not persona:
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse.create("not_found", "Agent persona not found").dict()
            )
        
        return AgentPersonaResponse.from_orm(persona)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_persona_failed", persona_id=str(persona_id), error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to retrieve persona").dict()
        )


@router.put(
    "/{persona_id}",
    response_model=AgentPersonaResponse,
    summary="Update Agent Persona",
    description="Update an existing agent persona (system personas cannot be modified)"
)
async def update_agent_persona(
    persona_id: uuid.UUID,
    request: UpdateAgentPersonaRequest,
    session: AsyncSession = Depends(get_session)
) -> AgentPersonaResponse:
    """Update an existing agent persona."""
    try:
        persona = await AgentPersonaService.update_persona(session, persona_id, request)
        
        if not persona:
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse.create("not_found", "Agent persona not found").dict()
            )
        
        return AgentPersonaResponse.from_orm(persona)
        
    except ValueError as e:
        if "Cannot modify system persona" in str(e):
            raise HTTPException(
                status_code=403,
                detail=ErrorResponse.create("forbidden", str(e)).dict()
            )
        elif "already exists" in str(e):
            raise HTTPException(
                status_code=409,
                detail=ErrorResponse.create("conflict", str(e)).dict()
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse.create("validation_error", str(e)).dict()
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("update_persona_failed", persona_id=str(persona_id), error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to update persona").dict()
        )


@router.delete(
    "/{persona_id}",
    status_code=204,
    summary="Delete Agent Persona",
    description="Delete an agent persona (system personas and personas in use cannot be deleted)"
)
async def delete_agent_persona(
    persona_id: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """Delete an agent persona."""
    try:
        deleted = await AgentPersonaService.delete_persona(session, persona_id)
        
        if not deleted:
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse.create("not_found", "Agent persona not found").dict()
            )
        
        # Return 204 No Content on successful deletion
        return
        
    except ValueError as e:
        if "Cannot delete system persona" in str(e) or "currently in use" in str(e):
            raise HTTPException(
                status_code=403,
                detail=ErrorResponse.create("forbidden", str(e)).dict()
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse.create("validation_error", str(e)).dict()
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("delete_persona_failed", persona_id=str(persona_id), error=str(e))
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to delete persona").dict()
        )