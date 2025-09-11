"""
Agent Persona CRUD Operations.

Core database operations for agent personas - Create, Read, Update, Delete.
This module focuses purely on data persistence operations.
"""

import uuid
from typing import Optional, List, Tuple

from sqlalchemy import select, func, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.agent import AgentPersona, ToolDefinition
from app.schemas.agent import CreateAgentPersonaRequest, UpdateAgentPersonaRequest

logger = get_logger(__name__)


class PersonaCRUD:
    """CRUD operations for agent personas."""
    
    @staticmethod
    async def get_by_id(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> Optional[AgentPersona]:
        """Get a single agent persona by ID."""
        result = await session.execute(
            select(AgentPersona).where(AgentPersona.persona_id == persona_id)
        )
        persona = result.scalar_one_or_none()
        
        if persona:
            logger.debug("persona_retrieved", persona_id=str(persona_id))
        else:
            logger.warning("persona_not_found", persona_id=str(persona_id))
            
        return persona
    
    @staticmethod
    async def get_by_name(
        session: AsyncSession,
        name: str
    ) -> Optional[AgentPersona]:
        """Get a persona by name."""
        result = await session.execute(
            select(AgentPersona).where(AgentPersona.name == name)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create(
        session: AsyncSession,
        request: CreateAgentPersonaRequest,
        created_by: Optional[str] = None
    ) -> AgentPersona:
        """Create a new agent persona."""
        # Check for name uniqueness
        existing = await PersonaCRUD.get_by_name(session, request.name)
        if existing:
            raise ValueError(f"Persona with name '{request.name}' already exists")
        
        # Validate tools exist
        if request.allowed_tools:
            await PersonaCRUD._validate_tools_exist(session, request.allowed_tools)
        
        # Create persona
        persona = AgentPersona(
            name=request.name,
            description=request.description,
            system_prompt=request.system_prompt,
            allowed_tools=request.allowed_tools,
            default_provider=request.default_provider,
            default_model=request.default_model,
            model_parameters=request.model_parameters or {},
            category=request.category,
            tags=request.tags or [],
            created_by=created_by
        )
        
        session.add(persona)
        await session.commit()
        await session.refresh(persona)
        
        logger.info(
            "persona_created",
            persona_id=str(persona.persona_id),
            name=persona.name,
            created_by=created_by
        )
        
        return persona
    
    @staticmethod
    async def update(
        session: AsyncSession,
        persona_id: uuid.UUID,
        request: UpdateAgentPersonaRequest
    ) -> Optional[AgentPersona]:
        """Update an existing agent persona."""
        persona = await PersonaCRUD.get_by_id(session, persona_id)
        if not persona:
            return None
        
        # Check if it's a system persona
        if persona.is_system:
            raise ValueError("Cannot modify system persona")
        
        # Check name uniqueness if name is being changed
        if request.name and request.name != persona.name:
            existing = await session.execute(
                select(AgentPersona).where(
                    and_(
                        AgentPersona.name == request.name,
                        AgentPersona.persona_id != persona_id
                    )
                )
            )
            if existing.scalar_one_or_none():
                raise ValueError(f"Persona with name '{request.name}' already exists")
        
        # Validate tools if provided
        if request.allowed_tools is not None:
            await PersonaCRUD._validate_tools_exist(session, request.allowed_tools)
        
        # Update fields
        update_fields = {}
        for field, value in request.dict(exclude_unset=True).items():
            if hasattr(persona, field):
                setattr(persona, field, value)
                update_fields[field] = value
        
        await session.commit()
        await session.refresh(persona)
        
        logger.info(
            "persona_updated",
            persona_id=str(persona_id),
            updated_fields=list(update_fields.keys())
        )
        
        return persona
    
    @staticmethod
    async def delete(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> bool:
        """Delete an agent persona."""
        persona = await PersonaCRUD.get_by_id(session, persona_id)
        if not persona:
            return False
        
        # Check if it's a system persona
        if persona.is_system:
            raise ValueError("Cannot delete system persona")
        
        await session.delete(persona)
        await session.commit()
        
        logger.info("persona_deleted", persona_id=str(persona_id))
        
        return True
    
    @staticmethod
    async def _validate_tools_exist(
        session: AsyncSession,
        tool_ids: List[str]
    ) -> None:
        """Validate that all tool IDs exist in the database."""
        if not tool_ids:
            return
            
        tools_query = await session.execute(
            select(ToolDefinition.tool_id).where(
                ToolDefinition.tool_id.in_(tool_ids)
            )
        )
        existing_tools = {tool for tool in tools_query.scalars().all()}
        invalid_tools = set(tool_ids) - existing_tools
        
        if invalid_tools:
            raise ValueError(f"Unknown tools: {', '.join(invalid_tools)}")