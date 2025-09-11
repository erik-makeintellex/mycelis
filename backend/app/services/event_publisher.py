"""
Event Publisher Service for NATS Integration.

Provides utilities for publishing events to NATS JetStream
from API endpoints and other services.
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Dict, Optional

import nats
from nats.js import JetStreamContext

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class EventPublisher:
    """
    Service for publishing events to NATS JetStream.
    
    Provides a simple interface for API endpoints and other services
    to publish events that drive the MCP workflow.
    """
    
    def __init__(self):
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self._connection_lock = False
    
    async def connect(self) -> None:
        """Connect to NATS if not already connected."""
        if self.nc and not self.nc.is_closed:
            return
        
        if self._connection_lock:
            # Wait for ongoing connection
            while self._connection_lock and (not self.nc or self.nc.is_closed):
                await asyncio.sleep(0.1)
            return
        
        self._connection_lock = True
        try:
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()
            
            # Ensure streams exist
            await self._ensure_streams()
            
            logger.info("event_publisher_connected")
            
        except Exception as e:
            logger.error(
                "event_publisher_connection_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
        finally:
            self._connection_lock = False
    
    async def disconnect(self) -> None:
        """Disconnect from NATS."""
        if self.nc and not self.nc.is_closed:
            await self.nc.close()
        logger.info("event_publisher_disconnected")
    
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
    
    async def publish_task_start(
        self, 
        task_id: str, 
        context: Dict[str, Any]
    ) -> None:
        """
        Publish task start event to initiate agent processing.
        
        Args:
            task_id: Task identifier
            context: Initial task context
        """
        await self.connect()
        
        message = {
            "task_id": task_id,
            "context": context,
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "task_start"
        }
        
        await self.js.publish(
            subject="task.start",
            payload=json.dumps(message).encode()
        )
        
        logger.info(
            "task_start_event_published",
            task_id=task_id
        )
    
    async def publish_agent_process(
        self, 
        task_id: str, 
        agent_type: str, 
        context: Dict[str, Any]
    ) -> None:
        """
        Publish agent processing request.
        
        Args:
            task_id: Task identifier
            agent_type: Type of agent to process
            context: Current task context
        """
        await self.connect()
        
        message = {
            "task_id": task_id,
            "context": context,
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "agent_process"
        }
        
        subject = f"task.agent.{agent_type}.process"
        
        await self.js.publish(
            subject=subject,
            payload=json.dumps(message).encode()
        )
        
        logger.info(
            "agent_process_event_published",
            task_id=task_id,
            agent_type=agent_type,
            subject=subject
        )
    
    async def publish_context_update(
        self, 
        task_id: str, 
        context: Dict[str, Any], 
        updated_by: str
    ) -> None:
        """
        Publish context update event.
        
        Args:
            task_id: Task identifier
            context: Updated context
            updated_by: Who/what updated the context
        """
        await self.connect()
        
        message = {
            "task_id": task_id,
            "context": context,
            "updated_by": updated_by,
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "context_update"
        }
        
        await self.js.publish(
            subject="task.context.updated",
            payload=json.dumps(message).encode()
        )
        
        logger.debug(
            "context_update_event_published",
            task_id=task_id,
            updated_by=updated_by
        )
    
    async def publish_task_complete(
        self, 
        task_id: str, 
        final_context: Dict[str, Any]
    ) -> None:
        """
        Publish task completion event.
        
        Args:
            task_id: Task identifier
            final_context: Final task context with outputs
        """
        await self.connect()
        
        message = {
            "task_id": task_id,
            "context": final_context,
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "task_complete"
        }
        
        await self.js.publish(
            subject="task.complete",
            payload=json.dumps(message).encode()
        )
        
        logger.info(
            "task_complete_event_published",
            task_id=task_id
        )


# Global event publisher instance
event_publisher = EventPublisher()