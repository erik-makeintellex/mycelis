"""
Base Agent Service for Event-Driven NATS Architecture.

All agents inherit from this base class and operate as standalone
services that subscribe to NATS subjects, process events, and
publish updated contexts back to NATS.
"""

import asyncio
import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional

import nats
from nats.js import JetStreamContext

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """
    Base class for all NATS-based agent services.
    
    Each agent:
    1. Subscribes to its specific NATS subject
    2. Processes context updates
    3. Publishes updated context back to NATS
    4. Handles errors gracefully
    """
    
    def __init__(self, agent_type: str):
        self.agent_type = agent_type
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False
        
        # NATS subjects for this agent
        self.input_subject = f"task.agent.{agent_type}.process"
        self.output_subject = "task.context.updated"
        self.error_subject = "task.context.error"
    
    async def start(self) -> None:
        """Start the agent service and begin listening for events."""
        try:
            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()
            
            # Ensure streams exist
            await self._ensure_streams()
            
            # Subscribe to agent-specific subject
            await self.js.subscribe(
                subject=self.input_subject,
                cb=self._handle_message,
                durable=f"{self.agent_type}_service",
                config=nats.js.api.ConsumerConfig(
                    ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                    max_deliver=3,
                    ack_wait=30,  # 30 second timeout
                )
            )
            
            self.running = True
            logger.info(
                "agent_service_started",
                agent_type=self.agent_type,
                input_subject=self.input_subject
            )
            
            # Keep service running
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(
                "agent_service_start_failed",
                agent_type=self.agent_type,
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    async def stop(self) -> None:
        """Stop the agent service."""
        self.running = False
        if self.nc:
            await self.nc.close()
        
        logger.info(
            "agent_service_stopped",
            agent_type=self.agent_type
        )
    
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
                # Stream doesn't exist, create it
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
    
    async def _handle_message(self, msg) -> None:
        """Handle incoming NATS message."""
        try:
            # Parse message data
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            context = data.get("context", {})
            
            logger.info(
                "agent_processing_started",
                agent_type=self.agent_type,
                task_id=task_id
            )
            
            # Process the context
            updated_context = await self.process_context(context)
            
            # Add agent message to context
            agent_message = {
                "from": self.agent_type,
                "to": "next_agent",
                "timestamp": datetime.utcnow().isoformat(),
                "content": f"Agent {self.agent_type} completed processing",
                "status": "completed"
            }
            updated_context["agent_messages"] = updated_context.get("agent_messages", [])
            updated_context["agent_messages"].append(agent_message)
            
            # Update execution state
            updated_context["execution_state"]["last_agent"] = self.agent_type
            updated_context["execution_state"]["current_step"] = f"{self.agent_type}_completed"
            
            # Publish updated context
            update_message = {
                "task_id": task_id,
                "context": updated_context,
                "updated_by": self.agent_type,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            await self.js.publish(
                subject=self.output_subject,
                payload=json.dumps(update_message).encode()
            )
            
            # Acknowledge message
            await msg.ack()
            
            logger.info(
                "agent_processing_completed",
                agent_type=self.agent_type,
                task_id=task_id
            )
            
        except Exception as e:
            logger.error(
                "agent_processing_failed",
                agent_type=self.agent_type,
                error=str(e),
                error_type=type(e).__name__
            )
            
            # Publish error
            error_message = {
                "task_id": data.get("task_id") if 'data' in locals() else "unknown",
                "agent": self.agent_type,
                "error": str(e),
                "error_type": type(e).__name__,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            try:
                await self.js.publish(
                    subject=self.error_subject,
                    payload=json.dumps(error_message).encode()
                )
            except:
                pass  # Don't fail on error publishing
            
            # NAK the message for retry
            await msg.nak()
    
    @abstractmethod
    async def process_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the context and return updated context.
        
        This method must be implemented by each specific agent.
        
        Args:
            context: Current context state
            
        Returns:
            Updated context object
        """
        pass