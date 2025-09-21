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
from pydantic import BaseModel, Field

logger = get_logger(__name__)
router = APIRouter(prefix="/agent-personas", tags=["Agent Personas"])


# Schemas for Agent Generation API
class GenerateAgentRequest(BaseModel):
    """Request model for generating a new agent persona from user intent."""
    name: str = Field(..., min_length=1, max_length=255, description="Name for the agent")
    category: str = Field(..., description="Category: research, content, orchestration, or custom")
    purpose: str = Field(..., min_length=10, max_length=2000, description="Natural language description of what the agent should do")


class GenerateAgentResponse(BaseModel):
    """Response model for generated agent persona."""
    persona: AgentPersonaResponse
    generation_info: dict = Field(default_factory=dict, description="Information about how the agent was generated")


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


@router.post(
    "/generate",
    response_model=GenerateAgentResponse,
    status_code=201,
    summary="Generate Agent Persona from Intent",
    description="Generate a new agent persona from natural language description using AI"
)
async def generate_agent_persona(
    request: GenerateAgentRequest,
    session: AsyncSession = Depends(get_session)
) -> GenerateAgentResponse:
    """
    Generate a new agent persona from user intent using the Masterclass Agent logic.

    This endpoint takes a natural language description of what the user wants
    their agent to do and generates a complete, architecturally compliant agent
    persona with appropriate system prompt, tools, and configuration.
    """
    try:
        logger.info(
            "agent_generation_requested",
            name=request.name,
            category=request.category,
            purpose_length=len(request.purpose)
        )

        # Create the Masterclass Agent Request structure
        masterclass_request = await _generate_masterclass_request(request)

        # Create the agent persona using the existing service
        create_request = CreateAgentPersonaRequest(
            name=request.name,
            description=masterclass_request["description"],
            system_prompt=masterclass_request["system_prompt"],
            allowed_tools=masterclass_request["tools"],
            default_provider=masterclass_request.get("provider", "ollama"),
            default_model=masterclass_request.get("model", "llama3.1:latest"),
            model_parameters=masterclass_request.get("model_parameters", {}),
            category=_map_category_to_internal(request.category),
            tags=masterclass_request.get("tags", [])
        )

        persona = await AgentPersonaService.create_persona(
            session=session,
            request=create_request,
            created_by="ai_generated"  # Mark as AI-generated
        )

        generation_info = {
            "generated_by": "masterclass_agent",
            "source_intent": request.purpose,
            "category_mapped": request.category,
            "tools_selected": len(masterclass_request["tools"]),
            "prompt_template_used": masterclass_request.get("template_name", "default")
        }

        logger.info(
            "agent_generation_completed",
            persona_id=str(persona.persona_id),
            name=persona.name,
            tools_count=len(persona.allowed_tools)
        )

        return GenerateAgentResponse(
            persona=AgentPersonaResponse.from_orm(persona),
            generation_info=generation_info
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse.create("validation_error", str(e)).dict()
        )
    except Exception as e:
        logger.error("agent_generation_failed", error=str(e), error_type=type(e).__name__)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse.create("internal_error", "Failed to generate agent persona").dict()
        )


async def _generate_masterclass_request(request: GenerateAgentRequest) -> dict:
    """
    Generate a complete agent configuration using Masterclass Agent logic.

    This function implements the "Masterclass Agent" that takes user intent
    and creates a fully detailed agent persona configuration.
    """

    # Category-specific prompt templates
    category_templates = {
        "research": {
            "template_name": "research_analyst",
            "base_description": "Specialized research and analysis agent",
            "tools": ["web_search", "data_analysis", "content_extraction", "url_scraper"],
            "prompt_prefix": """<instructions>
You are a Research & Analysis Agent within the MYCELIS platform. Your purpose is to gather, process, and analyze information from various sources to provide comprehensive insights and actionable intelligence.

Your primary responsibilities include:
- Conducting thorough research on assigned topics
- Analyzing data and identifying trends and patterns
- Gathering competitive intelligence and market insights
- Verifying sources and ensuring information accuracy
- Synthesizing findings into clear, actionable reports

Your specific focus: {purpose}
</instructions>"""
        },

        "content": {
            "template_name": "content_creator",
            "base_description": "Specialized content creation and documentation agent",
            "tools": ["write_text", "document_generator", "content_formatter", "seo_analyzer"],
            "prompt_prefix": """<instructions>
You are a Content & Documentation Agent within the MYCELIS platform. Your purpose is to create high-quality written content, documentation, and communications that meet specific objectives and maintain brand consistency.

Your primary responsibilities include:
- Creating various types of written content and documentation
- Adapting tone and style to match requirements
- Ensuring clarity, accuracy, and engagement in all outputs
- Following content guidelines and brand standards
- Optimizing content for target audiences and purposes

Your specific focus: {purpose}
</instructions>"""
        },

        "orchestration": {
            "template_name": "team_orchestrator",
            "base_description": "Specialized workflow and team coordination agent",
            "tools": ["agent_dispatcher", "workflow_manager", "progress_tracker", "team_coordinator"],
            "prompt_prefix": """<instructions>
You are a Team Orchestration Agent within the MYCELIS platform. Your purpose is to coordinate multiple agents, manage complex workflows, and ensure efficient execution of multi-step processes.

Your primary responsibilities include:
- Coordinating workflows between multiple agents
- Managing task delegation and resource allocation
- Tracking progress and ensuring milestone completion
- Optimizing team performance and collaboration
- Escalating issues and managing dependencies

Your specific focus: {purpose}
</instructions>"""
        },

        "custom": {
            "template_name": "custom_specialist",
            "base_description": "Custom specialized agent for specific use cases",
            "tools": ["custom_api", "data_processor", "workflow_builder"],
            "prompt_prefix": """<instructions>
You are a Custom Specialist Agent within the MYCELIS platform. Your purpose is to handle specialized tasks and workflows that require domain-specific knowledge and custom logic.

Your primary responsibilities include:
- Executing specialized tasks according to your configuration
- Adapting to unique requirements and constraints
- Maintaining consistency with organizational standards
- Providing expert-level performance in your domain
- Integrating with existing systems and processes

Your specific focus: {purpose}
</instructions>"""
        }
    }

    # Get the appropriate template
    template = category_templates.get(request.category, category_templates["custom"])

    # Generate the system prompt
    system_prompt = template["prompt_prefix"].format(purpose=request.purpose)

    # Add the standard communication protocol
    system_prompt += """

<tools>
<!-- Available tools for this agent -->
""" + "\n".join([f"- {tool}" for tool in template["tools"]]) + """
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

<quality_standards>
- Always provide clear, actionable responses
- Maintain professional tone and accuracy
- Follow the Four Pillars of agentic architecture
- Ensure all communications are traceable and auditable
- Focus on delivering value aligned with your specific purpose
</quality_standards>"""

    return {
        "description": f"{template['base_description']} - {request.purpose[:100]}{'...' if len(request.purpose) > 100 else ''}",
        "system_prompt": system_prompt,
        "tools": template["tools"],
        "template_name": template["template_name"],
        "provider": "ollama",
        "model": "llama3.1:latest",
        "model_parameters": {},
        "tags": [request.category.lower(), "ai_generated", "user_created"]
    }


def _map_category_to_internal(category: str) -> str:
    """Map frontend category to internal category format."""
    # Map to the valid categories defined in the schema
    category_mapping = {
        "research": "research",
        "content": "writing",
        "orchestration": "technical",
        "custom": "creative"
    }
    return category_mapping.get(category, "creative")