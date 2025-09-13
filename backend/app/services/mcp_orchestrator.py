"""
MCP Orchestration Service - Agent Execution Loop.

This service handles the core MCP orchestration loop:
1. Listens for agent processing events
2. Loads AgentPersona and MCP Document
3. Executes agent turns with tool interactions
4. Updates MCP Document with results
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional, List

import nats
from nats.js import JetStreamContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger
from app.models.agent import AgentPersona
from app.models.task import Task, TaskContext
from app.schemas.mcp.document import MCPDocument, MCPTurn
from app.schemas.mcp.validators import validate_mcp_document
from app.services.event_publisher import event_publisher
from app.libs.mcp_tools import mcp_registry

logger = get_logger(__name__)


class MCPOrchestrator:
    """
    MCP Document Orchestration Service.
    
    Handles the core agent execution loop following the Model Context Protocol.
    This service processes agent turns, handles tool interactions, and maintains
    the MCP Document state.
    """
    
    def __init__(self):
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False
        self._subscribers = []
    
    async def start(self) -> None:
        """Start the MCP Orchestrator service."""
        if self.running:
            return
        
        logger.info("mcp_orchestrator_starting")
        
        # Connect to NATS
        self.nc = await nats.connect(settings.NATS_URL)
        self.js = self.nc.jetstream()
        
        # Subscribe to agent processing events
        subscriber = await self.js.pull_subscribe(
            subject="task.agent.*.process",
            durable="mcp_orchestrator_agent_process"
        )
        self._subscribers.append(subscriber)
        
        self.running = True
        
        # Start the event processing loop
        asyncio.create_task(self._process_agent_events(subscriber))
        
        logger.info("mcp_orchestrator_started")
    
    async def stop(self) -> None:
        """Stop the MCP Orchestrator service."""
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
        
        logger.info("mcp_orchestrator_stopped")
    
    async def _process_agent_events(self, subscriber) -> None:
        """Process incoming agent processing events."""
        while self.running:
            try:
                # Fetch messages with timeout
                messages = await subscriber.fetch(1, timeout=1.0)
                
                for msg in messages:
                    await self._handle_agent_process(msg)
                    await msg.ack()
                    
            except nats.errors.TimeoutError:
                # Normal timeout, continue
                continue
            except Exception as e:
                logger.error(
                    "agent_event_processing_error",
                    error=str(e),
                    error_type=type(e).__name__
                )
                await asyncio.sleep(1.0)
    
    async def _handle_agent_process(self, msg) -> None:
        """
        Handle agent processing event.
        
        Args:
            msg: NATS message containing agent processing request
        """
        try:
            # Parse the message
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            
            logger.info(
                "processing_agent_event",
                task_id=task_id
            )
            
            # Load task, persona, and context
            async with AsyncSessionLocal() as session:
                task = await session.get(Task, task_id)
                if not task or not task.context:
                    logger.error("task_or_context_not_found", task_id=task_id)
                    return
                
                # Execute agent processing loop
                await self._execute_agent_loop(session, task)
                
        except Exception as e:
            logger.error(
                "agent_process_handler_error",
                error=str(e),
                error_type=type(e).__name__,
                task_id=data.get("task_id", "unknown")
            )
    
    async def _execute_agent_loop(
        self, 
        session: AsyncSession, 
        task: Task
    ) -> None:
        """
        Execute the main agent processing loop.
        
        This implements the core MCP orchestration pattern:
        1. Load MCP Document from database
        2. Determine next agent action
        3. Execute agent turn (possibly with tools)
        4. Update MCP Document
        5. Persist changes
        """
        try:
            # Load and validate MCP Document
            mcp_document = validate_mcp_document(task.context.context_data)
            
            # Determine if agent should act
            latest_turn = mcp_document.get_latest_turn()
            
            # If latest turn is from user or tool_output, agent should respond
            should_respond = (
                not latest_turn or 
                latest_turn.role in ["user", "tool_output"]
            )
            
            if not should_respond:
                logger.debug(
                    "agent_no_action_needed",
                    task_id=str(task.task_id),
                    latest_turn_role=latest_turn.role if latest_turn else None
                )
                return
            
            # Load agent persona (simplified - use first active persona)
            from sqlalchemy import select
            result = await session.execute(
                select(AgentPersona)
                .where(AgentPersona.is_active == True)
                .limit(1)
            )
            persona = result.scalar_one_or_none()
            
            if not persona:
                logger.error("no_active_persona", task_id=str(task.task_id))
                return
            
            # Execute agent turn
            await self._execute_agent_turn(session, task, mcp_document, persona)
            
        except Exception as e:
            logger.error(
                "agent_loop_execution_error",
                error=str(e),
                error_type=type(e).__name__,
                task_id=str(task.task_id)
            )
    
    async def _execute_agent_turn(
        self,
        session: AsyncSession,
        task: Task,
        mcp_document: MCPDocument,
        persona: AgentPersona
    ) -> None:
        """
        Execute a single agent turn.
        
        This creates an assistant turn with optional internal monologue
        and potentially tool usage.
        """
        # For this implementation, create a simple assistant response
        # In a full implementation, this would integrate with AI models
        
        # Add internal monologue turn
        internal_monologue = f"""
        <internal_monologue>
        I need to process this task: {task.description}
        Task type: {task.task_type}
        Current status: {task.status}
        
        Let me analyze what actions are needed and use available tools if necessary.
        </internal_monologue>
        """
        
        assistant_turn = MCPTurn(
            role="assistant",
            content="I'm processing this task. Let me start by analyzing the requirements.",
            agent_id=str(persona.persona_id),
            internal_monologue=internal_monologue.strip(),
            metadata={
                "persona_name": persona.name,
                "persona_category": persona.category
            }
        )
        
        mcp_document.add_turn(assistant_turn)
        
        # Example: Use a tool if the persona has file system access
        if "write_text_file" in persona.allowed_tools:
            await self._execute_tool_sequence(mcp_document, persona, task)
        
        # Update database
        task.context.context_data = mcp_document.dict()
        task.context.version += 1
        task.context.last_updated_by = f"persona_{persona.persona_id}"
        task.context.updated_at = datetime.utcnow()
        
        # Update task progress
        task.progress_percentage = min(task.progress_percentage + 25, 100)
        task.current_step = "agent_processed"
        
        await session.commit()
        
        # Publish context update event
        await event_publisher.publish_context_update(
            task_id=str(task.task_id),
            context=mcp_document.dict(),
            updated_by=f"persona_{persona.persona_id}"
        )
        
        # Check if task should be completed
        if task.progress_percentage >= 100:
            await self._complete_task(session, task, mcp_document)
        
        logger.info(
            "agent_turn_executed",
            task_id=str(task.task_id),
            persona_id=str(persona.persona_id),
            progress=task.progress_percentage
        )
    
    async def _execute_tool_sequence(
        self,
        mcp_document: MCPDocument,
        persona: AgentPersona,
        task: Task
    ) -> None:
        """
        Execute a tool sequence as an example of MCP tool usage.
        
        This demonstrates the tool_code -> tool_output pattern.
        """
        # Create a tool_code turn
        tool_turn = MCPTurn(
            role="tool_code",
            content="Using file system tool to create a task summary",
            tool_name="write_text_file",
            tool_params={
                "path": f"/tmp/task_{task.task_id}_summary.txt",
                "content": f"Task Summary:\nTitle: {task.title}\nDescription: {task.description}\nType: {task.task_type}\nStatus: {task.status}"
            },
            agent_id=str(persona.persona_id)
        )
        
        mcp_document.add_turn(tool_turn)
        
        # Execute the tool
        try:
            result_turn = mcp_registry.execute_from_turn(tool_turn)
            mcp_document.add_turn(result_turn)
        except Exception as e:
            # Create error tool_output turn
            error_turn = MCPTurn(
                role="tool_output",
                content=f"Tool execution failed: {str(e)}",
                tool_name="write_text_file",
                agent_id=str(persona.persona_id),
                metadata={"success": False, "error": str(e)}
            )
            mcp_document.add_turn(error_turn)
    
    async def _complete_task(
        self,
        session: AsyncSession,
        task: Task,
        mcp_document: MCPDocument
    ) -> None:
        """Complete the task and publish completion event."""
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        task.current_step = "completed"
        
        # Add final assistant turn
        final_turn = MCPTurn(
            role="assistant",
            content="Task has been completed successfully.",
            metadata={"completion_timestamp": datetime.utcnow().isoformat()}
        )
        
        mcp_document.add_turn(final_turn)
        mcp_document.status = "completed"
        
        task.context.context_data = mcp_document.dict()
        await session.commit()
        
        # Publish completion event
        await event_publisher.publish_task_complete(
            task_id=str(task.task_id),
            final_context=mcp_document.dict()
        )
        
        logger.info(
            "task_completed",
            task_id=str(task.task_id)
        )


# Global orchestrator instance
mcp_orchestrator = MCPOrchestrator()