"""
Agent Factory Service - Pillar IV Implementation.

This service implements the Dynamic Agent Orchestration pattern by:
1. Listening for task.start events on NATS
2. Loading AgentPersona from database
3. Initializing MCP Documents
4. Beginning orchestration loops
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

import nats
from nats.js import JetStreamContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger
from app.models.agent import AgentPersona
from app.models.task import Task, TaskContext
from app.schemas.mcp.document import MCPDocument, MCPTurn
from app.services.event_publisher import event_publisher
from app.libs.mcp_tools import mcp_registry

logger = get_logger(__name__)


class AgentFactory:
    """
    Dynamic Agent Orchestration Service.
    
    The Agent Factory listens for task.start events and spawns
    appropriate agents based on task requirements and persona definitions.
    This implements Pillar IV of the Four Pillars architecture.
    """
    
    def __init__(self):
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False
        self._subscribers = []
    
    async def start(self) -> None:
        """Start the Agent Factory service."""
        if self.running:
            return
        
        logger.info("agent_factory_starting")
        
        # Connect to NATS
        self.nc = await nats.connect(settings.NATS_URL)
        self.js = self.nc.jetstream()
        
        # Subscribe to task.start events
        subscriber = await self.js.pull_subscribe(
            subject="task.start",
            durable="agent_factory_task_start"
        )
        self._subscribers.append(subscriber)
        
        self.running = True
        
        # Start the event processing loop
        asyncio.create_task(self._process_task_start_events(subscriber))
        
        logger.info("agent_factory_started")
    
    async def stop(self) -> None:
        """Stop the Agent Factory service."""
        if not self.running:
            return
        
        self.running = False
        
        # Unsubscribe from all subscriptions
        for subscriber in self._subscribers:
            try:
                await subscriber.unsubscribe()
            except Exception as e:
                logger.warning("subscriber_unsubscribe_error", error=str(e))
        
        # Close NATS connection
        if self.nc and not self.nc.is_closed:
            await self.nc.close()
        
        logger.info("agent_factory_stopped")
    
    async def _process_task_start_events(self, subscriber) -> None:
        """
        Process incoming task.start events.
        
        This is the main orchestration loop that:
        1. Receives task.start events
        2. Loads task and persona data
        3. Initializes MCP Document
        4. Begins agent processing
        """
        while self.running:
            try:
                # Fetch messages with timeout
                messages = await subscriber.fetch(1, timeout=1.0)
                
                for msg in messages:
                    await self._handle_task_start(msg)
                    await msg.ack()
                    
            except nats.errors.TimeoutError:
                # Normal timeout, continue
                continue
            except Exception as e:
                logger.error(
                    "task_start_processing_error",
                    error=str(e),
                    error_type=type(e).__name__
                )
                await asyncio.sleep(1.0)
    
    async def _handle_task_start(self, msg) -> None:
        """
        Handle a single task.start event.
        
        Args:
            msg: NATS message containing task start data
        """
        try:
            # Parse the message
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            context_data = data.get("context", {})
            
            logger.info(
                "processing_task_start",
                task_id=task_id
            )
            
            # Load task and determine agent persona
            async with AsyncSessionLocal() as session:
                task = await session.get(Task, task_id)
                if not task:
                    logger.error("task_not_found", task_id=task_id)
                    return
                
                # Initialize MCP Document if not exists
                if not task.context:
                    await self._initialize_mcp_document(session, task, context_data)
                
                # Determine which agent persona to use
                persona = await self._select_agent_persona(session, task)
                if not persona:
                    logger.error("no_suitable_persona", task_id=task_id)
                    return
                
                # Begin orchestration
                await self._begin_orchestration(session, task, persona)
                
        except Exception as e:
            logger.error(
                "task_start_handler_error",
                error=str(e),
                error_type=type(e).__name__,
                task_id=data.get("task_id", "unknown")
            )
    
    async def _initialize_mcp_document(
        self, 
        session: AsyncSession, 
        task: Task, 
        context_data: Dict[str, Any]
    ) -> None:
        """
        Initialize MCP Document for a new task.
        
        Args:
            session: Database session
            task: Task instance
            context_data: Initial context data
        """
        # Create initial MCP document with user turn
        initial_turn = MCPTurn(
            role="user",
            content=task.description or "Process this task",
            metadata={
                "task_type": task.task_type,
                "task_id": str(task.task_id),
                "priority": task.priority
            }
        )
        
        mcp_document = MCPDocument(
            turns=[initial_turn],
            task_id=str(task.task_id),
            status="active",
            metadata=context_data
        )
        
        # Store in database
        task_context = TaskContext(
            task_id=task.task_id,
            context_data=mcp_document.dict(),
            version=1,
            last_updated_by="agent_factory"
        )
        
        session.add(task_context)
        await session.commit()
        
        logger.info(
            "mcp_document_initialized",
            task_id=str(task.task_id),
            document_id=mcp_document.document_id
        )
    
    async def _select_agent_persona(
        self, 
        session: AsyncSession, 
        task: Task
    ) -> Optional[AgentPersona]:
        """
        Select appropriate AgentPersona for the task.
        
        Args:
            session: Database session
            task: Task instance
            
        Returns:
            AgentPersona or None if no suitable persona found
        """
        # For now, use simple task_type matching
        # This can be enhanced with more sophisticated selection logic
        
        from sqlalchemy import select
        
        result = await session.execute(
            select(AgentPersona)
            .where(AgentPersona.is_active == True)
            .where(AgentPersona.category == task.task_type)
            .limit(1)
        )
        
        persona = result.scalar_one_or_none()
        
        if not persona:
            # Fallback to any active persona
            result = await session.execute(
                select(AgentPersona)
                .where(AgentPersona.is_active == True)
                .limit(1)
            )
            persona = result.scalar_one_or_none()
        
        return persona
    
    async def _begin_orchestration(
        self, 
        session: AsyncSession, 
        task: Task, 
        persona: AgentPersona
    ) -> None:
        """
        Begin agent orchestration for the task.
        
        Args:
            session: Database session
            task: Task instance
            persona: Selected AgentPersona
        """
        # Update task status
        task.status = "in_progress"
        task.started_at = datetime.utcnow()
        task.current_step = "agent_processing"
        
        await session.commit()
        
        # Publish agent processing event
        await event_publisher.publish_agent_process(
            task_id=str(task.task_id),
            agent_type=persona.category or "generic",
            context=task.context.context_data if task.context else {}
        )
        
        logger.info(
            "orchestration_started",
            task_id=str(task.task_id),
            persona_id=str(persona.persona_id),
            persona_name=persona.name
        )


# Global agent factory instance
agent_factory = AgentFactory()