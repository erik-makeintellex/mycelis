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
    """Advanced query operations for Agent Persona discovery and filtering.

    This class provides sophisticated query capabilities for Agent Personas,
    including complex filtering, full-text search, sorting, and pagination.
    It is optimized for high-performance data retrieval with support for
    various access patterns needed by the UI and API layers.

    Key features:
    - Multi-criteria filtering with flexible combinations
    - Full-text search across name and description fields
    - Flexible sorting on any persona attribute
    - Efficient pagination with accurate total counts
    - Category-based organization and filtering
    - Usage-based ranking and recommendations

    All query methods are designed for optimal database performance
    and include appropriate logging for monitoring and debugging.
    """
    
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
        """Lists Agent Personas with comprehensive filtering and pagination support.

        This is the primary query method for persona discovery, providing flexible
        filtering capabilities that can be combined for complex searches. It includes
        efficient pagination and sorting for optimal user experience.

        :param session: Active async database session
        :type session: AsyncSession
        :param limit: Maximum number of personas to return (default 20)
        :type limit: int
        :param offset: Number of records to skip for pagination (default 0)
        :type offset: int
        :param category: Optional filter by persona category
        :type category: Optional[str]
        :param is_active: Optional filter by active status
        :type is_active: Optional[bool]
        :param search: Optional text search across name and description
        :type search: Optional[str]
        :param sort_by: Field name to sort by (default 'name')
        :type sort_by: str
        :param sort_order: Sort direction - 'asc' or 'desc' (default 'asc')
        :type sort_order: str
        :return: Tuple of (matching personas list, total count)
        :rtype: Tuple[List[AgentPersona], int]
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
        """Performs full-text search across Agent Persona name and description fields.

        This method provides fast text-based search capabilities using database
        case-insensitive pattern matching. It's optimized for interactive search
        experiences where users type partial matches.

        :param session: Active async database session
        :type session: AsyncSession
        :param search_term: Text to search for in name and description
        :type search_term: str
        :param limit: Maximum number of results to return (default 20)
        :type limit: int
        :return: List of matching Agent Personas
        :rtype: List[AgentPersona]
        """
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
        """Retrieves all Agent Personas belonging to a specific category.

        This method is used for category-based navigation and organization,
        allowing users to browse personas by their functional groupings
        (e.g., 'Research', 'Writing', 'Analysis').

        :param session: Active async database session
        :type session: AsyncSession
        :param category: The category name to filter by
        :type category: str
        :param active_only: If True, only return active personas (default True)
        :type active_only: bool
        :return: List of Agent Personas in the specified category
        :rtype: List[AgentPersona]
        """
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
        """Retrieves the most frequently used Agent Personas.

        This method provides usage-based recommendations by ranking personas
        by their execution frequency. It's useful for highlighting popular
        or proven-effective personas to users.

        :param session: Active async database session
        :type session: AsyncSession
        :param limit: Maximum number of personas to return (default 10)
        :type limit: int
        :return: List of most-used Agent Personas, sorted by usage count
        :rtype: List[AgentPersona]
        """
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
        """Retrieves recently used Agent Personas ordered by last usage time.

        This method supports 'recent activity' views and quick access to
        personas that have been used recently, improving user workflow
        efficiency by surfacing relevant options.

        :param session: Active async database session
        :type session: AsyncSession
        :param limit: Maximum number of personas to return (default 10)
        :type limit: int
        :return: List of recently used Agent Personas, sorted by last usage
        :rtype: List[AgentPersona]
        """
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
        """Constructs database filter conditions for persona queries.

        This internal method builds SQLAlchemy filter expressions from the
        provided criteria, ensuring consistent filtering logic across all
        query operations. It handles optional parameters gracefully.

        :param category: Optional category to filter by
        :type category: Optional[str]
        :param is_active: Optional active status to filter by
        :type is_active: Optional[bool]
        :param search: Optional text search term
        :type search: Optional[str]
        :return: List of SQLAlchemy filter conditions
        :rtype: List
        """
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
        """Applies sorting criteria to a persona query.

        This internal method handles dynamic sorting on any persona attribute,
        with fallback to name sorting if an invalid field is specified.
        It supports both ascending and descending sort orders.

        :param query: SQLAlchemy query object to apply sorting to
        :type query: Query
        :param sort_by: Name of the field to sort by
        :type sort_by: str
        :param sort_order: Sort direction - 'asc' or 'desc'
        :type sort_order: str
        :return: Query object with sorting applied
        :rtype: Query
        """
        sort_column = getattr(AgentPersona, sort_by, AgentPersona.name)
        
        if sort_order == "desc":
            return query.order_by(desc(sort_column))
        else:
            return query.order_by(asc(sort_column))