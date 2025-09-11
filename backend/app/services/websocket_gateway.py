"""
WebSocket Gateway Service - Real-time Event Streaming to Frontend.

This service manages WebSocket connections from frontend clients and
relays NATS events in real-time, providing live updates of task
context changes to the UI.
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Set

import nats
from nats.js import JetStreamContext
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.core.logging import get_logger
from app.models.task import TaskContext

logger = get_logger(__name__)


class WebSocketConnection:
    """Represents a single WebSocket connection from frontend."""
    
    def __init__(self, websocket: WebSocket, connection_id: str):
        self.websocket = websocket
        self.connection_id = connection_id
        self.subscribed_tasks: Set[str] = set()
        self.connected_at = datetime.utcnow()
        self.is_active = True
    
    async def send_message(self, message: Dict[str, Any]) -> None:
        """Send message to frontend client."""
        try:
            await self.websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.warning(
                "websocket_send_failed",
                connection_id=self.connection_id,
                error=str(e)
            )
            self.is_active = False
    
    async def close(self) -> None:
        """Close the WebSocket connection."""
        try:
            await self.websocket.close()
        except:
            pass
        self.is_active = False


class WebSocketGateway:
    """
    WebSocket Gateway for real-time event streaming.
    
    Manages WebSocket connections from frontend clients and
    streams NATS events to provide live task updates.
    """
    
    def __init__(self):
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.connections: Dict[str, WebSocketConnection] = {}
        self.task_subscribers: Dict[str, Set[str]] = {}  # task_id -> connection_ids
        self.running = False
        
        # NATS subjects to relay to WebSocket clients
        self.context_update_subject = "task.context.updated"
        self.context_error_subject = "task.context.error"
        self.task_start_subject = "task.start"
        self.task_complete_subject = "task.complete"
    
    async def start_nats_bridge(self) -> None:
        """Start the NATS to WebSocket bridge."""
        try:
            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()
            
            # Set up subscriptions to relay events
            await self._setup_nats_subscriptions()
            
            self.running = True
            logger.info("websocket_gateway_nats_bridge_started")
            
        except Exception as e:
            logger.error(
                "websocket_gateway_nats_start_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    async def stop_nats_bridge(self) -> None:
        """Stop the NATS bridge."""
        self.running = False
        if self.nc:
            await self.nc.close()
        
        logger.info("websocket_gateway_nats_bridge_stopped")
    
    async def _setup_nats_subscriptions(self) -> None:
        """Set up NATS subscriptions to relay events to WebSocket clients."""
        
        # Subscribe to context updates
        await self.js.subscribe(
            subject=self.context_update_subject,
            cb=self._relay_context_update,
            durable="websocket_gateway_context_updates",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                deliver_policy=nats.js.api.DeliverPolicy.NEW,
            )
        )
        
        # Subscribe to context errors
        await self.js.subscribe(
            subject=self.context_error_subject,
            cb=self._relay_context_error,
            durable="websocket_gateway_context_errors",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                deliver_policy=nats.js.api.DeliverPolicy.NEW,
            )
        )
        
        # Subscribe to task lifecycle events
        await self.js.subscribe(
            subject=self.task_start_subject,
            cb=self._relay_task_start,
            durable="websocket_gateway_task_starts",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                deliver_policy=nats.js.api.DeliverPolicy.NEW,
            )
        )
        
        await self.js.subscribe(
            subject=self.task_complete_subject,
            cb=self._relay_task_complete,
            durable="websocket_gateway_task_complete",
            config=nats.js.api.ConsumerConfig(
                ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                deliver_policy=nats.js.api.DeliverPolicy.NEW,
            )
        )
        
        logger.info("websocket_gateway_nats_subscriptions_ready")
    
    async def handle_connection(self, websocket: WebSocket) -> None:
        """Handle a new WebSocket connection from frontend."""
        connection_id = str(uuid.uuid4())
        
        try:
            await websocket.accept()
            
            connection = WebSocketConnection(websocket, connection_id)
            self.connections[connection_id] = connection
            
            logger.info(
                "websocket_connection_established",
                connection_id=connection_id,
                total_connections=len(self.connections)
            )
            
            # Send initial connection confirmation
            await connection.send_message({
                "type": "connection_established",
                "connection_id": connection_id,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Handle messages from client
            await self._handle_client_messages(connection)
            
        except WebSocketDisconnect:
            logger.info(
                "websocket_connection_disconnected",
                connection_id=connection_id
            )
        except Exception as e:
            logger.error(
                "websocket_connection_error",
                connection_id=connection_id,
                error=str(e),
                error_type=type(e).__name__
            )
        finally:
            await self._cleanup_connection(connection_id)
    
    async def _handle_client_messages(self, connection: WebSocketConnection) -> None:
        """Handle messages from WebSocket client."""
        try:
            while connection.is_active:
                data = await connection.websocket.receive_text()
                message = json.loads(data)
                
                message_type = message.get("type")
                
                if message_type == "subscribe_task":
                    await self._handle_task_subscription(connection, message)
                elif message_type == "unsubscribe_task":
                    await self._handle_task_unsubscription(connection, message)
                elif message_type == "get_current_context":
                    await self._handle_get_current_context(connection, message)
                elif message_type == "ping":
                    await connection.send_message({
                        "type": "pong",
                        "timestamp": datetime.utcnow().isoformat()
                    })
                else:
                    logger.warning(
                        "websocket_unknown_message_type",
                        connection_id=connection.connection_id,
                        message_type=message_type
                    )
                
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(
                "websocket_message_handling_error",
                connection_id=connection.connection_id,
                error=str(e)
            )
    
    async def _handle_task_subscription(
        self, 
        connection: WebSocketConnection, 
        message: Dict[str, Any]
    ) -> None:
        """Handle task subscription request from client."""
        task_id = message.get("task_id")
        
        if not task_id:
            await connection.send_message({
                "type": "error",
                "message": "task_id is required for subscription"
            })
            return
        
        # Add to subscriptions
        connection.subscribed_tasks.add(task_id)
        
        if task_id not in self.task_subscribers:
            self.task_subscribers[task_id] = set()
        self.task_subscribers[task_id].add(connection.connection_id)
        
        logger.debug(
            "websocket_task_subscribed",
            connection_id=connection.connection_id,
            task_id=task_id
        )
        
        # Send current context immediately
        await self._send_current_context(connection, task_id)
        
        # Confirm subscription
        await connection.send_message({
            "type": "task_subscribed",
            "task_id": task_id,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def _handle_task_unsubscription(
        self, 
        connection: WebSocketConnection, 
        message: Dict[str, Any]
    ) -> None:
        """Handle task unsubscription request from client."""
        task_id = message.get("task_id")
        
        if task_id in connection.subscribed_tasks:
            connection.subscribed_tasks.remove(task_id)
            
            if task_id in self.task_subscribers:
                self.task_subscribers[task_id].discard(connection.connection_id)
                if not self.task_subscribers[task_id]:
                    del self.task_subscribers[task_id]
        
        await connection.send_message({
            "type": "task_unsubscribed",
            "task_id": task_id,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def _handle_get_current_context(
        self, 
        connection: WebSocketConnection, 
        message: Dict[str, Any]
    ) -> None:
        """Handle request for current context state."""
        task_id = message.get("task_id")
        
        if not task_id:
            await connection.send_message({
                "type": "error",
                "message": "task_id is required"
            })
            return
        
        await self._send_current_context(connection, task_id)
    
    async def _send_current_context(
        self, 
        connection: WebSocketConnection, 
        task_id: str
    ) -> None:
        """Send current context state to client."""
        try:
            async with get_session() as session:
                result = await session.execute(
                    select(TaskContext)
                    .where(TaskContext.task_id == uuid.UUID(task_id))
                )
                task_context = result.scalar_one_or_none()
                
                if task_context:
                    await connection.send_message({
                        "type": "context_update",
                        "task_id": task_id,
                        "context": task_context.context_data,
                        "version": task_context.version,
                        "last_updated_by": task_context.last_updated_by,
                        "updated_at": task_context.updated_at.isoformat(),
                        "timestamp": datetime.utcnow().isoformat()
                    })
                else:
                    await connection.send_message({
                        "type": "error",
                        "message": f"Task context not found: {task_id}"
                    })
                    
        except Exception as e:
            logger.error(
                "websocket_send_current_context_failed",
                connection_id=connection.connection_id,
                task_id=task_id,
                error=str(e)
            )
            await connection.send_message({
                "type": "error",
                "message": "Failed to retrieve current context"
            })
    
    async def _cleanup_connection(self, connection_id: str) -> None:
        """Clean up a disconnected WebSocket connection."""
        if connection_id in self.connections:
            connection = self.connections[connection_id]
            
            # Remove from task subscriptions
            for task_id in connection.subscribed_tasks:
                if task_id in self.task_subscribers:
                    self.task_subscribers[task_id].discard(connection_id)
                    if not self.task_subscribers[task_id]:
                        del self.task_subscribers[task_id]
            
            # Remove connection
            del self.connections[connection_id]
            
            logger.info(
                "websocket_connection_cleaned_up",
                connection_id=connection_id,
                remaining_connections=len(self.connections)
            )
    
    # NATS event relay methods
    
    async def _relay_context_update(self, msg) -> None:
        """Relay context update event to subscribed WebSocket clients."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            
            if task_id in self.task_subscribers:
                websocket_message = {
                    "type": "context_update",
                    "task_id": task_id,
                    "context": data.get("context", {}),
                    "updated_by": data.get("updated_by", "unknown"),
                    "timestamp": data.get("timestamp", datetime.utcnow().isoformat())
                }
                
                await self._broadcast_to_task_subscribers(task_id, websocket_message)
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "context_update_relay_failed",
                error=str(e)
            )
            await msg.nak()
    
    async def _relay_context_error(self, msg) -> None:
        """Relay context error event to subscribed WebSocket clients."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            
            if task_id in self.task_subscribers:
                websocket_message = {
                    "type": "context_error",
                    "task_id": task_id,
                    "agent": data.get("agent", "unknown"),
                    "error": data.get("error", "Unknown error"),
                    "timestamp": data.get("timestamp", datetime.utcnow().isoformat())
                }
                
                await self._broadcast_to_task_subscribers(task_id, websocket_message)
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "context_error_relay_failed",
                error=str(e)
            )
            await msg.nak()
    
    async def _relay_task_start(self, msg) -> None:
        """Relay task start event to subscribed WebSocket clients."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            
            if task_id in self.task_subscribers:
                websocket_message = {
                    "type": "task_started",
                    "task_id": task_id,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                await self._broadcast_to_task_subscribers(task_id, websocket_message)
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "task_start_relay_failed",
                error=str(e)
            )
            await msg.nak()
    
    async def _relay_task_complete(self, msg) -> None:
        """Relay task completion event to subscribed WebSocket clients."""
        try:
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            
            if task_id in self.task_subscribers:
                websocket_message = {
                    "type": "task_completed",
                    "task_id": task_id,
                    "context": data.get("context", {}),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                await self._broadcast_to_task_subscribers(task_id, websocket_message)
            
            await msg.ack()
            
        except Exception as e:
            logger.error(
                "task_complete_relay_failed",
                error=str(e)
            )
            await msg.nak()
    
    async def _broadcast_to_task_subscribers(
        self, 
        task_id: str, 
        message: Dict[str, Any]
    ) -> None:
        """Broadcast message to all WebSocket clients subscribed to a task."""
        if task_id not in self.task_subscribers:
            return
        
        disconnected_connections = []
        
        for connection_id in self.task_subscribers[task_id]:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                if connection.is_active:
                    await connection.send_message(message)
                else:
                    disconnected_connections.append(connection_id)
        
        # Clean up disconnected connections
        for connection_id in disconnected_connections:
            await self._cleanup_connection(connection_id)


# Global gateway instance
websocket_gateway = WebSocketGateway()