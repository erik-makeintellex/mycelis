"""
Agent Persona Analytics Operations.

Analytics and performance tracking for agent personas including
execution history, performance metrics, and usage statistics.
"""

import uuid
from datetime import datetime, date
from typing import Dict, Any, List, Optional, Tuple

from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.agent import AgentPersona, AgentExecution
from app.schemas.agent import PersonaPerformanceSummary

logger = get_logger(__name__)


class PersonaAnalytics:
    """Comprehensive analytics operations for Agent Persona performance tracking.

    This class provides advanced analytics capabilities for monitoring and analyzing
    Agent Persona performance, usage patterns, and execution history. It enables
    data-driven insights into agent effectiveness and system optimization.

    Key features:
    - Execution history with flexible filtering
    - Performance metrics and success rates
    - Tool usage analysis and optimization insights
    - Usage pattern detection for resource planning
    - Real-time status checking for active personas

    All analytics operations are designed for high-volume data processing
    with efficient database queries and memory-conscious data structures.
    """
    
    @staticmethod
    async def get_execution_history(
        session: AsyncSession,
        persona_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0,
        status: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Tuple[List[AgentExecution], int]:
        """Retrieves paginated execution history for a specific Agent Persona.

        This method provides comprehensive filtering capabilities for analyzing
        persona execution patterns over time, with support for status filtering
        and date range queries.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to analyze
        :type persona_id: uuid.UUID
        :param limit: Maximum number of executions to return (default 20)
        :type limit: int
        :param offset: Number of records to skip for pagination (default 0)
        :type offset: int
        :param status: Optional execution status filter (e.g., 'completed', 'failed')
        :type status: Optional[str]
        :param date_from: Optional start date for filtering executions
        :type date_from: Optional[date]
        :param date_to: Optional end date for filtering executions
        :type date_to: Optional[date]
        :return: Tuple of (execution list, total count) for pagination
        :rtype: Tuple[List[AgentExecution], int]
        """
        # Build query
        query = select(AgentExecution).where(AgentExecution.persona_id == persona_id)
        count_query = select(func.count(AgentExecution.execution_id)).where(
            AgentExecution.persona_id == persona_id
        )
        
        # Apply filters
        filters = PersonaAnalytics._build_execution_filters(status, date_from, date_to)
        
        if filters:
            query = query.where(and_(*filters))
            count_query = count_query.where(and_(*filters))
        
        # Order by most recent first
        query = query.order_by(desc(AgentExecution.started_at))
        
        # Apply pagination
        query = query.offset(offset).limit(limit)
        
        # Execute queries
        executions_result = await session.execute(query)
        count_result = await session.execute(count_query)
        
        executions = executions_result.scalars().all()
        total = count_result.scalar()
        
        return list(executions), total
    
    @staticmethod
    async def get_performance_summary(
        session: AsyncSession,
        persona_id: uuid.UUID,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> PersonaPerformanceSummary:
        """Generates comprehensive performance metrics for an Agent Persona.

        This method calculates key performance indicators including success rates,
        average processing times, token usage statistics, and tool usage patterns.
        The data is used for performance optimization and capacity planning.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to analyze
        :type persona_id: uuid.UUID
        :param date_from: Optional start date for performance analysis period
        :type date_from: Optional[date]
        :param date_to: Optional end date for performance analysis period
        :type date_to: Optional[date]
        :return: Comprehensive performance summary with metrics and insights
        :rtype: PersonaPerformanceSummary
        """
        # Base query for executions in date range
        base_query = select(AgentExecution).where(AgentExecution.persona_id == persona_id)
        
        filters = PersonaAnalytics._build_execution_filters(None, date_from, date_to)
        if filters:
            base_query = base_query.where(and_(*filters))
        
        # Get all executions for analysis
        result = await session.execute(base_query)
        executions = result.scalars().all()
        
        # Calculate metrics
        total_executions = len(executions)
        successful_executions = len([e for e in executions if e.status == "completed"])
        failed_executions = len([e for e in executions if e.status == "failed"])
        
        success_rate = successful_executions / total_executions if total_executions > 0 else 0.0
        
        # Calculate averages for completed executions
        completed_executions = [e for e in executions if e.status == "completed"]
        
        avg_processing_time = None
        avg_tokens = None
        
        if completed_executions:
            processing_times = [e.processing_time_ms for e in completed_executions if e.processing_time_ms]
            if processing_times:
                avg_processing_time = sum(processing_times) / len(processing_times)
            
            token_counts = [e.tokens_used for e in completed_executions if e.tokens_used]
            if token_counts:
                avg_tokens = sum(token_counts) / len(token_counts)
        
        # Get most used tools
        most_used_tools = PersonaAnalytics._analyze_tool_usage(executions)
        
        # Date range
        date_range = {}
        if executions:
            earliest = min(e.started_at for e in executions)
            latest = max(e.started_at for e in executions)
            date_range = {"from": earliest, "to": latest}
        
        return PersonaPerformanceSummary(
            total_executions=total_executions,
            successful_executions=successful_executions,
            failed_executions=failed_executions,
            success_rate=success_rate,
            average_processing_time_ms=avg_processing_time,
            average_tokens_used=avg_tokens,
            most_used_tools=most_used_tools,
            date_range=date_range
        )
    
    @staticmethod
    async def check_persona_in_use(
        session: AsyncSession,
        persona_id: uuid.UUID
    ) -> bool:
        """Checks if an Agent Persona is currently executing tasks.

        This method is essential for safe persona management, preventing
        modification or deletion of personas that are actively processing
        tasks or waiting in execution queues.

        :param session: Active async database session
        :type session: AsyncSession
        :param persona_id: Unique identifier of the persona to check
        :type persona_id: uuid.UUID
        :return: True if persona has pending or running executions, False otherwise
        :rtype: bool
        """
        result = await session.execute(
            select(func.count(AgentExecution.execution_id)).where(
                and_(
                    AgentExecution.persona_id == persona_id,
                    AgentExecution.status.in_(["pending", "running"])
                )
            )
        )
        return result.scalar() > 0
    
    @staticmethod
    def _build_execution_filters(
        status: Optional[str],
        date_from: Optional[date],
        date_to: Optional[date]
    ) -> List:
        """Constructs database filter conditions for execution queries.

        This internal method builds SQLAlchemy filter expressions based on
        the provided criteria, ensuring consistent filtering logic across
        all analytics operations.

        :param status: Optional execution status to filter by
        :type status: Optional[str]
        :param date_from: Optional start date for time-based filtering
        :type date_from: Optional[date]
        :param date_to: Optional end date for time-based filtering
        :type date_to: Optional[date]
        :return: List of SQLAlchemy filter conditions
        :rtype: List
        """
        filters = []
        
        if status:
            filters.append(AgentExecution.status == status)
        
        if date_from:
            filters.append(AgentExecution.started_at >= date_from)
        
        if date_to:
            # Include the entire day
            date_to_end = datetime.combine(date_to, datetime.max.time())
            filters.append(AgentExecution.started_at <= date_to_end)
        
        return filters
    
    @staticmethod
    def _analyze_tool_usage(executions: List[AgentExecution]) -> List[Dict[str, Any]]:
        """Analyzes tool usage patterns from execution history.

        This method processes execution records to identify the most frequently
        used tools, providing insights for tool optimization and capacity planning.
        Results are sorted by usage frequency for easy identification of patterns.

        :param executions: List of agent executions to analyze
        :type executions: List[AgentExecution]
        :return: List of tool usage statistics, sorted by frequency (top 10)
        :rtype: List[Dict[str, Any]]
        """
        tool_counts = {}
        
        for execution in executions:
            if execution.tools_used:
                for tool_usage in execution.tools_used:
                    if isinstance(tool_usage, dict) and "tool" in tool_usage:
                        tool_name = tool_usage["tool"]
                        tool_counts[tool_name] = tool_counts.get(tool_name, 0) + 1
        
        # Sort by usage count and return top 10
        sorted_tools = sorted(tool_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {"tool": tool, "usage_count": count}
            for tool, count in sorted_tools[:10]
        ]