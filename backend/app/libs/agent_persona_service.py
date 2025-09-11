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
    """
    Unified service for managing agent personas.
    
    This service coordinates between specialized modules to provide
    a complete interface for all persona-related operations.
    """
    
    # CRUD Operations
    @staticmethod
    async def get_persona_by_id(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> Optional[AgentPersona]:
        """Get a single agent persona by ID."""
        return await PersonaCRUD.get_by_id(session, persona_id)
    
    @staticmethod
    async def create_persona(
        session: AsyncSession,
        request: CreateAgentPersonaRequest,
        created_by: Optional[str] = None
    ) -> AgentPersona:
        """Create a new agent persona."""
        return await PersonaCRUD.create(session, request, created_by)
    
    @staticmethod
    async def update_persona(
        session: AsyncSession,
        persona_id: uuid.UUID,
        request: UpdateAgentPersonaRequest
    ) -> Optional[AgentPersona]:
        """Update an existing agent persona."""
        return await PersonaCRUD.update(session, persona_id, request)
    
    @staticmethod
    async def delete_persona(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> bool:
        """Delete an agent persona with business rules validation."""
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
        """List agent personas with filtering, pagination, and sorting."""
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
        """Get execution history for a persona."""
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
        """Get performance summary for a persona."""
        return await PersonaAnalytics.get_performance_summary(
            session, persona_id, date_from, date_to
        )