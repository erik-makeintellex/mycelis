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
    """Comprehensive CRUD operations for Agent Persona management.

    This class provides all database operations needed to create, read, update,
    and delete Agent Personas in the system. It handles data validation,
    uniqueness constraints, and permission checks to ensure data integrity.

    Key features:
    - Name uniqueness validation
    - Tool existence validation
    - System persona protection (cannot be modified/deleted)
    - Comprehensive logging for audit trails
    - Safe error handling with descriptive messages

    All methods are designed to be used within async database sessions
    and follow proper transaction management patterns.
    """
    
    @staticmethod
    async def get_by_id(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> Optional[AgentPersona]:
        """Retrieves a single Agent Persona by its unique identifier.

        This method performs a database lookup for the specified persona ID
        and includes appropriate logging for audit trails.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to retrieve
        :type persona_id: uuid.UUID
        :return: The Agent Persona if found, None if not found
        :rtype: Optional[AgentPersona]
        """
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
        """Retrieves an Agent Persona by its name.

        This method is primarily used for name uniqueness validation
        during persona creation and updates.

        :param session: Active async database session
        :type session: AsyncSession
        :param name: Name of the persona to find
        :type name: str
        :return: The Agent Persona if found, None if not found
        :rtype: Optional[AgentPersona]
        """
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
        """Creates a new Agent Persona in the database.

        This method performs comprehensive validation including name uniqueness
        and tool existence before creating the persona. It handles all database
        operations within a proper transaction context.

        :param session: Active async database session
        :type session: AsyncSession
        :param request: Validated request containing persona details
        :type request: CreateAgentPersonaRequest
        :param created_by: Optional identifier of the user creating the persona
        :type created_by: Optional[str]
        :return: The newly created Agent Persona
        :rtype: AgentPersona
        :raises ValueError: If name already exists or invalid tools specified
        """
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
        """Updates an existing Agent Persona with new data.

        This method performs validation checks including system persona protection,
        name uniqueness (if name is changed), and tool existence validation.
        Only specified fields in the request are updated.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to update
        :type persona_id: uuid.UUID
        :param request: Update request containing new values (only set fields are updated)
        :type request: UpdateAgentPersonaRequest
        :return: The updated Agent Persona if found, None if not found
        :rtype: Optional[AgentPersona]
        :raises ValueError: If trying to modify system persona, name conflict, or invalid tools
        """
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
        """Deletes an Agent Persona from the database.

        This method includes protection against deleting system personas
        and handles the database transaction properly.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to delete
        :type persona_id: uuid.UUID
        :return: True if persona was found and deleted, False if not found
        :rtype: bool
        :raises ValueError: If attempting to delete a system persona
        """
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
        """Validates that all specified tool IDs exist in the database.

        This internal method ensures data integrity by verifying that
        all tools referenced by a persona actually exist before allowing
        the persona creation or update to proceed.

        :param session: Active async database session
        :type session: AsyncSession
        :param tool_ids: List of tool identifiers to validate
        :type tool_ids: List[str]
        :return: None if all tools exist
        :rtype: None
        :raises ValueError: If any tool IDs are not found in the database
        """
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