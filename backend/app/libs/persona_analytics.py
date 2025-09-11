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
    """Analytics operations for agent personas."""
    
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
        """Get execution history for a persona."""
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
        """Get performance summary for a persona."""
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
        """Check if persona is currently in use (has running executions)."""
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
        """Build filter conditions for execution queries."""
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
        """Analyze tool usage from executions."""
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