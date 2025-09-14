"""
Agent Persona Service - Unified business logic interface.

This service provides a high-level interface for all agent persona operations,
delegating to specialized modules for different concerns (CRUD, queries, analytics).
"""

import uuid
from datetime import date
from typing import List, Optional, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.agent import AgentPersona, AgentExecution
from app.schemas.agent import (
    CreateAgentPersonaRequest,
    UpdateAgentPersonaRequest,
    PersonaPerformanceSummary
)
from app.libs.persona_crud import PersonaCRUD
from app.libs.persona_queries import PersonaQueries
from app.libs.persona_analytics import PersonaAnalytics

logger = get_logger(__name__)


class AgentPersonaService:
    """Unified high-level service for comprehensive Agent Persona management.

    This service acts as the primary orchestration layer for all persona-related
    operations, coordinating between specialized modules (CRUD, Queries, Analytics)
    to provide a cohesive, business-logic-aware interface. It enforces business
    rules and provides transaction management across multiple operations.

    Architecture:
    - Delegates CRUD operations to PersonaCRUD
    - Leverages PersonaQueries for complex filtering and searching
    - Uses PersonaAnalytics for performance insights and usage tracking
    - Enforces business rules (e.g., preventing deletion of active personas)
    - Provides unified error handling and logging

    This service is the recommended entry point for all persona operations
    from API endpoints and other high-level components.
    """
    
    # CRUD Operations
    @staticmethod
    async def get_persona_by_id(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> Optional[AgentPersona]:
        """Retrieves a single Agent Persona by its unique identifier.

        This method provides the primary lookup mechanism for personas,
        used by API endpoints and other services that need persona details.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to retrieve
        :type persona_id: uuid.UUID
        :return: The Agent Persona if found, None if not found
        :rtype: Optional[AgentPersona]
        """
        return await PersonaCRUD.get_by_id(session, persona_id)
    
    @staticmethod
    async def create_persona(
        session: AsyncSession,
        request: CreateAgentPersonaRequest,
        created_by: Optional[str] = None
    ) -> AgentPersona:
        """Creates a new Agent Persona with full validation and business logic.

        This method handles the complete persona creation workflow including
        validation, uniqueness checks, and proper transaction management.
        It delegates to PersonaCRUD while providing service-level logging.

        :param session: Active async database session
        :type session: AsyncSession
        :param request: Validated creation request with persona details
        :type request: CreateAgentPersonaRequest
        :param created_by: Optional identifier of the creating user
        :type created_by: Optional[str]
        :return: The newly created Agent Persona
        :rtype: AgentPersona
        :raises ValueError: If validation fails or business rules are violated
        """
        return await PersonaCRUD.create(session, request, created_by)
    
    @staticmethod
    async def update_persona(
        session: AsyncSession,
        persona_id: uuid.UUID,
        request: UpdateAgentPersonaRequest
    ) -> Optional[AgentPersona]:
        """Updates an existing Agent Persona with validation and business rules.

        This method provides the complete update workflow including existence
        checking, validation, and transaction management. It enforces business
        rules such as system persona protection.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to update
        :type persona_id: uuid.UUID
        :param request: Update request with new values (only set fields updated)
        :type request: UpdateAgentPersonaRequest
        :return: The updated Agent Persona if found, None if not found
        :rtype: Optional[AgentPersona]
        :raises ValueError: If validation fails or business rules are violated
        """
        return await PersonaCRUD.update(session, persona_id, request)
    
    @staticmethod
    async def delete_persona(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> bool:
        """Deletes an Agent Persona with comprehensive business rule validation.

        This method enforces critical business rules including checking if
        the persona is currently in use before allowing deletion. It provides
        safe deletion with proper validation and error handling.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to delete
        :type persona_id: uuid.UUID
        :return: True if persona was found and deleted, False if not found
        :rtype: bool
        :raises ValueError: If persona is in use or deletion violates business rules
        """
        # Check if persona is in use before allowing deletion
        if await PersonaAnalytics.check_persona_in_use(session, persona_id):
            raise ValueError("Cannot delete persona that is currently in use")
        
        return await PersonaCRUD.delete(session, persona_id)
    
    # Query Operations
    @staticmethod
    async def list_personas(
        session: AsyncSession,
        limit: int = 20,
        offset: int = 0,
        category: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
        sort_by: str = "name",
        sort_order: str = "asc"
    ) -> Tuple[List[AgentPersona], int]:
        """Lists Agent Personas with comprehensive filtering and pagination.

        This method provides the primary interface for persona discovery,
        supporting flexible filtering, text search, sorting, and pagination
        for optimal user experience and performance.

        :param session: Active async database session
        :type session: AsyncSession
        :param limit: Maximum number of personas to return (default 20)
        :type limit: int
        :param offset: Number of records to skip for pagination (default 0)
        :type offset: int
        :param category: Optional category filter
        :type category: Optional[str]
        :param is_active: Optional active status filter
        :type is_active: Optional[bool]
        :param search: Optional text search across name and description
        :type search: Optional[str]
        :param sort_by: Field to sort by (default 'name')
        :type sort_by: str
        :param sort_order: Sort direction - 'asc' or 'desc' (default 'asc')
        :type sort_order: str
        :return: Tuple of (persona list, total count) for pagination
        :rtype: Tuple[List[AgentPersona], int]
        """
        return await PersonaQueries.list_with_filters(
            session, limit, offset, category, is_active, search, sort_by, sort_order
        )
    
    @staticmethod
    async def search_personas(
        session: AsyncSession,
        search_term: str,
        limit: int = 20
    ) -> List[AgentPersona]:
        """Search personas by text."""
        return await PersonaQueries.search_by_text(session, search_term, limit)
    
    @staticmethod
    async def get_personas_by_category(
        session: AsyncSession,
        category: str,
        active_only: bool = True
    ) -> List[AgentPersona]:
        """Get all personas in a specific category."""
        return await PersonaQueries.get_by_category(session, category, active_only)
    
    # Analytics Operations
    @staticmethod
    async def get_persona_executions(
        session: AsyncSession,
        persona_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0,
        status: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Tuple[List[AgentExecution], int]:
        """Retrieves execution history for a specific Agent Persona.

        This method provides comprehensive execution tracking with validation
        that the persona exists before attempting to retrieve its execution history.
        It supports flexible filtering for detailed analysis.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona
        :type persona_id: uuid.UUID
        :param limit: Maximum executions to return (default 20)
        :type limit: int
        :param offset: Records to skip for pagination (default 0)
        :type offset: int
        :param status: Optional status filter (e.g., 'completed', 'failed')
        :type status: Optional[str]
        :param date_from: Optional start date for filtering
        :type date_from: Optional[date]
        :param date_to: Optional end date for filtering
        :type date_to: Optional[date]
        :return: Tuple of (execution list, total count) for pagination
        :rtype: Tuple[List[AgentExecution], int]
        :raises ValueError: If the specified persona does not exist
        """
        # Verify persona exists first
        persona = await PersonaCRUD.get_by_id(session, persona_id)
        if not persona:
            raise ValueError("Persona not found")
        
        return await PersonaAnalytics.get_execution_history(
            session, persona_id, limit, offset, status, date_from, date_to
        )
    
    @staticmethod
    async def get_persona_performance(
        session: AsyncSession,
        persona_id: uuid.UUID,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> PersonaPerformanceSummary:
        """Generates comprehensive performance analytics for an Agent Persona.

        This method provides detailed performance metrics including success rates,
        processing times, token usage, and tool usage patterns. The data is
        essential for persona optimization and capacity planning.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to analyze
        :type persona_id: uuid.UUID
        :param date_from: Optional start date for analysis period
        :type date_from: Optional[date]
        :param date_to: Optional end date for analysis period
        :type date_to: Optional[date]
        :return: Comprehensive performance summary with detailed metrics
        :rtype: PersonaPerformanceSummary
        """
        return await PersonaAnalytics.get_performance_summary(
            session, persona_id, date_from, date_to
        )