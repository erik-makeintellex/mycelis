"""
Agent Persona Query Operations.

Advanced querying capabilities for agent personas including filtering,
pagination, searching, and sorting operations.
"""

import uuid
from typing import Dict, Any, List, Optional, Tuple

from sqlalchemy import select, func, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.agent import AgentPersona

logger = get_logger(__name__)


class PersonaQueries:
    """Advanced query operations for agent personas."""
    
    @staticmethod
    async def list_with_filters(
        session: AsyncSession,
        limit: int = 20,
        offset: int = 0,
        category: Optional[str] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
        sort_by: str = "name",
        sort_order: str = "asc"
    ) -> Tuple[List[AgentPersona], int]:
        """
        List agent personas with filtering, pagination, and sorting.
        
        Returns:
            Tuple of (personas_list, total_count)
        """
        # Build base query
        query = select(AgentPersona)
        count_query = select(func.count(AgentPersona.persona_id))
        
        # Apply filters
        filters = PersonaQueries._build_filters(category, is_active, search)
        
        if filters:
            query = query.where(and_(*filters))
            count_query = count_query.where(and_(*filters))
        
        # Apply sorting
        query = PersonaQueries._apply_sorting(query, sort_by, sort_order)
        
        # Apply pagination
        query = query.offset(offset).limit(limit)
        
        # Execute queries
        personas_result = await session.execute(query)
        count_result = await session.execute(count_query)
        
        personas = personas_result.scalars().all()
        total = count_result.scalar()
        
        logger.info(
            "personas_listed",
            count=len(personas),
            total=total,
            category=category,
            search=search
        )
        
        return list(personas), total
    
    @staticmethod
    async def search_by_text(
        session: AsyncSession,
        search_term: str,
        limit: int = 20
    ) -> List[AgentPersona]:
        """Search personas by text in name and description."""
        search_pattern = f"%{search_term}%"
        
        query = select(AgentPersona).where(
            or_(
                AgentPersona.name.ilike(search_pattern),
                AgentPersona.description.ilike(search_pattern)
            )
        ).limit(limit)
        
        result = await session.execute(query)
        personas = result.scalars().all()
        
        logger.info("personas_searched", term=search_term, count=len(personas))
        
        return list(personas)
    
    @staticmethod
    async def get_by_category(
        session: AsyncSession,
        category: str,
        active_only: bool = True
    ) -> List[AgentPersona]:
        """Get all personas in a specific category."""
        filters = [AgentPersona.category == category]
        
        if active_only:
            filters.append(AgentPersona.is_active == True)
        
        query = select(AgentPersona).where(and_(*filters))
        result = await session.execute(query)
        
        return list(result.scalars().all())
    
    @staticmethod
    async def get_most_used(
        session: AsyncSession,
        limit: int = 10
    ) -> List[AgentPersona]:
        """Get the most frequently used personas."""
        query = select(AgentPersona).where(
            AgentPersona.is_active == True
        ).order_by(
            desc(AgentPersona.usage_count)
        ).limit(limit)
        
        result = await session.execute(query)
        
        return list(result.scalars().all())
    
    @staticmethod
    async def get_recently_used(
        session: AsyncSession,
        limit: int = 10
    ) -> List[AgentPersona]:
        """Get recently used personas."""
        query = select(AgentPersona).where(
            and_(
                AgentPersona.is_active == True,
                AgentPersona.last_used_at.isnot(None)
            )
        ).order_by(
            desc(AgentPersona.last_used_at)
        ).limit(limit)
        
        result = await session.execute(query)
        
        return list(result.scalars().all())
    
    @staticmethod
    def _build_filters(
        category: Optional[str],
        is_active: Optional[bool],
        search: Optional[str]
    ) -> List:
        """Build filter conditions for persona queries."""
        filters = []
        
        if category:
            filters.append(AgentPersona.category == category)
        
        if is_active is not None:
            filters.append(AgentPersona.is_active == is_active)
        
        if search:
            search_term = f"%{search}%"
            filters.append(
                or_(
                    AgentPersona.name.ilike(search_term),
                    AgentPersona.description.ilike(search_term)
                )
            )
        
        return filters
    
    @staticmethod
    def _apply_sorting(query, sort_by: str, sort_order: str):
        """Apply sorting to persona query."""
        sort_column = getattr(AgentPersona, sort_by, AgentPersona.name)
        
        if sort_order == "desc":
            return query.order_by(desc(sort_column))
        else:
            return query.order_by(asc(sort_column))