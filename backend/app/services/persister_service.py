"""
Persister Service - NATS to PostgreSQL Bridge.

This background service subscribes to NATS context update events
and persists them to the PostgreSQL task_contexts table, maintaining
the authoritative state of all task contexts in the database.
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

import nats
from nats.js import JetStreamContext
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.core.logging import get_logger
from app.models.task import Task, TaskContext

logger = get_logger(__name__)


class PersisterService:
    """
    Background service that persists NATS context updates to PostgreSQL.
    
    This service ensures that all context changes from agents are 
    durably stored in the database, providing the authoritative
    source of truth for task state.
    """
    
    def __init__(self):
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False
        
        # NATS subjects this service subscribes to
        self.context_update_subject = "task.context.updated"
        self.context_error_subject = "task.context.error"
        self.task_start_subject = "task.start"
        self.task_complete_subject = "task.complete"
    
    async def start(self) -> None:
        """Start the persister service."""
        try:
            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()
            
            # Ensure streams exist
            await self._ensure_streams()
            
            # Subscribe to all relevant subjects
            await self._setup_subscriptions()
            
            self.running = True
            logger.info("persister_service_started")
            
            # Keep service running
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(
                "persister_service_start_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    async def stop(self) -> None:
        """Stop the persister service."""
        self.running = False
        if self.nc:
            await self.nc.close()
        
        logger.info("persister_service_stopped")
    
    async def _ensure_streams(self) -> None:
        """Ensure required NATS JetStream streams exist."""
        streams_config = [
            {
                "name": "TASKS",
                "subjects": ["task.>"],
                "retention": "workqueue",
                "max_age": 24 * 60 * 60,  # 24 hours
            }
        ]
        
        for stream_config in streams_config:
            try:
                await self.js.stream_info(stream_config["name"])
            except:
                await self.js.add_stream(
                    name=stream_config["name"],
                    subjects=stream_config["subjects"],
                    retention=stream_config["retention"],
                    max_age=stream_config["max_age"]
                )
                logger.info(
                    "jetstream_stream_created",
                    stream_name=stream_config["name"]
                )
    
    async def _setup_subscriptions(self) -> None:
        """Set up subscriptions to all relevant NATS subjects."""
        
        # Subscribe to context updates
        await self.js.subscribe(
            subject=self.context_update_subject,
            cb=self._handle_context_update,
            durable="persister_context_updates",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                max_deliver=5,
                ack_wait=30,
            )
        )
        
        # Subscribe to context errors
        await self.js.subscribe(
            subject=self.context_error_subject,
            cb=self._handle_context_error,
            durable="persister_context_errors",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                max_deliver=3,
                ack_wait=30,
            )
        )
        
        # Subscribe to task lifecycle events
        await self.js.subscribe(
            subject=self.task_start_subject,
            cb=self._handle_task_start,
            durable="persister_task_starts",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                max_deliver=3,
                ack_wait=30,
            )
        )
        
        await self.js.subscribe(
            subject=self.task_complete_subject,
            cb=self._handle_task_complete,
            durable="persister_task_complete",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                max_deliver=3,
                ack_wait=30,
            )
        )
        
        logger.info(
            "persister_subscriptions_ready",
            subjects=[
                self.context_update_subject,
                self.context_error_subject,
                self.task_start_subject,
                self.task_complete_subject
            ]
        )
    
    async def _handle_context_update(self, msg) -> None:
        """Handle context update events from agents."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            context = data.get("context", {})
            updated_by = data.get("updated_by", "unknown")
            
            logger.debug(
                "context_update_received",
                task_id=task_id,
                updated_by=updated_by
            )
            
            async with get_session() as session:
                # Update context in database
                await self._persist_context_update(
                    session, task_id, context, updated_by
                )
                
                # Update task status if needed
                await self._update_task_status(session, task_id, context)
                
                await session.commit()
            
            await msg.ack()
            
            logger.debug(
                "context_update_persisted",
                task_id=task_id,
                updated_by=updated_by
            )
            
        except Exception as e:
            logger.error(
                "context_update_persist_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            await msg.nak()
    
    async def _handle_context_error(self, msg) -> None:
        """Handle context error events."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            agent = data.get("agent", "unknown")
            error = data.get("error", "Unknown error")
            
            logger.warning(
                "context_error_received",
                task_id=task_id,
                agent=agent,
                error=error
            )
            
            async with get_session() as session:
                # Update task with error status
                await session.execute(
                    update(Task)
                    .where(Task.task_id == uuid.UUID(task_id))
                    .values(
                        status="failed",
                        error_message=f"Agent {agent}: {error}",
                        updated_at=datetime.utcnow()
                    )
                )
                
                # Also update context with error state
                result = await session.execute(
                    select(TaskContext)
                    .where(TaskContext.task_id == uuid.UUID(task_id))
                )
                task_context = result.scalar_one_or_none()
                
                if task_context:
                    context = task_context.context_data.copy()
                    context["execution_state"]["completion_status"] = "error"
                    context["execution_state"]["error_agent"] = agent
                    context["execution_state"]["error_message"] = error
                    
                    await session.execute(
                        update(TaskContext)
                        .where(TaskContext.task_id == uuid.UUID(task_id))
                        .values(
                            context_data=context,
                            version=TaskContext.version + 1,
                            last_updated_by=f"{agent}_error",
                            updated_at=datetime.utcnow()
                        )
                    )
                
                await session.commit()
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "context_error_persist_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            await msg.nak()
    
    async def _handle_task_start(self, msg) -> None:
        """Handle task start events."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            
            logger.info("task_start_received", task_id=task_id)
            
            async with get_session() as session:
                await session.execute(
                    update(Task)
                    .where(Task.task_id == uuid.UUID(task_id))
                    .values(
                        status="running",
                        started_at=datetime.utcnow(),
                        updated_at=datetime.utcnow()
                    )
                )
                await session.commit()
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "task_start_persist_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            await msg.nak()
    
    async def _handle_task_complete(self, msg) -> None:
        """Handle task completion events."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            final_context = data.get("context", {})
            
            logger.info("task_complete_received", task_id=task_id)
            
            async with get_session() as session:
                # Update task as completed
                await session.execute(
                    update(Task)
                    .where(Task.task_id == uuid.UUID(task_id))
                    .values(
                        status="completed",
                        progress_percentage=100,
                        completed_at=datetime.utcnow(),
                        result=final_context.get("outputs", {}),
                        updated_at=datetime.utcnow()
                    )
                )
                
                # Update final context
                await session.execute(
                    update(TaskContext)
                    .where(TaskContext.task_id == uuid.UUID(task_id))
                    .values(
                        context_data=final_context,
                        version=TaskContext.version + 1,
                        last_updated_by="task_completion",
                        updated_at=datetime.utcnow()
                    )
                )
                
                await session.commit()
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "task_complete_persist_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            await msg.nak()
    
    async def _persist_context_update(
        self,
        session: AsyncSession,
        task_id: str,
        context: Dict[str, Any],
        updated_by: str
    ) -> None:
        """Persist a context update to the database."""
        
        await session.execute(
            update(TaskContext)
            .where(TaskContext.task_id == uuid.UUID(task_id))
            .values(
                context_data=context,
                version=TaskContext.version + 1,
                last_updated_by=updated_by,
                updated_at=datetime.utcnow()
            )
        )
    
    async def _update_task_status(
        self,
        session: AsyncSession,
        task_id: str,
        context: Dict[str, Any]
    ) -> None:
        """Update task status based on context state."""
        
        execution_state = context.get("execution_state", {})
        completion_status = execution_state.get("completion_status", "pending")
        current_step = execution_state.get("current_step", "unknown")
        
        # Calculate progress percentage
        progress = 0
        if completion_status == "completed":
            progress = 100
        elif "research" in current_step:
            progress = 25
        elif "content" in current_step or "writer" in current_step:
            progress = 60
        elif "format" in current_step:
            progress = 85
        
        # Update task record
        update_values = {
            "current_step": current_step,
            "progress_percentage": progress,
            "updated_at": datetime.utcnow()
        }
        
        if completion_status == "error":
            update_values["status"] = "failed"
        elif completion_status == "completed":
            update_values["status"] = "completed"
            update_values["completed_at"] = datetime.utcnow()
        
        await session.execute(
            update(Task)
            .where(Task.task_id == uuid.UUID(task_id))
            .values(**update_values)
        )


# Standalone service entry point
async def main():
    """Run the Persister Service."""
    service = PersisterService()
    try:
        await service.start()
    except KeyboardInterrupt:
        logger.info("persister_service_shutdown_requested")
    finally:
        await service.stop()


if __name__ == "__main__":
    asyncio.run(main())