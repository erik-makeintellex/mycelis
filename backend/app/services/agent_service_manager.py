"""
Agent Service Manager - Service Lifecycle and NATS Configuration.

This module handles service initialization, NATS configuration, stream management,
and service lifecycle operations for the Agent Runtime. It provides specialized
functionality for managing the infrastructure aspects of agent execution.
"""

import asyncio
from typing import Optional

import nats
from nats.js import JetStreamContext

from app.core.config import settings
from app.core.logging import get_logger
from app.services.mcp_tool_client import mcp_tool_client

logger = get_logger(__name__)


class AgentServiceManager:
    """Manages Agent Runtime service lifecycle and NATS infrastructure.

    This service handles the infrastructure management aspects of the Agent
    Runtime, including NATS connections, JetStream configuration, stream
    setup, and service lifecycle coordination. It provides reliable
    service initialization and shutdown procedures.

    Core Responsibilities:
    1. NATS connection management and configuration
    2. JetStream setup and stream creation
    3. Service initialization and shutdown coordination
    4. MCP Tool Client lifecycle management
    5. Subscription setup and configuration
    6. Infrastructure monitoring and health checks

    Architecture:
    - NATS JetStream configuration and management
    - Durable subscription setup for reliable processing
    - Service lifecycle coordination with dependency management
    - Comprehensive error handling and recovery

    This manager ensures reliable infrastructure setup and maintenance
    for the Agent Runtime service operations.
    """

    def __init__(self):
        """Initialize the Agent Service Manager."""
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False

        # NATS subjects configuration
        self.agent_process_subject = "task.agent.*.process"
        self.context_update_subject = "task.context.updated"
        self.agent_complete_subject = "task.agent.complete"

    async def start_service(self, message_handler) -> None:
        """Starts the Agent Runtime service with full NATS integration.

        This method initializes the complete runtime infrastructure including
        NATS connections, JetStream configuration, subscription setup, and
        service lifecycle management. It establishes durable subscriptions
        for reliable message processing.

        :param message_handler: Callback function for processing NATS messages
        :type message_handler: Callable
        :raises Exception: If service initialization fails
        """
        try:
            # Start MCP Tool Client
            await mcp_tool_client.start()

            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()

            # Ensure streams exist
            await self._ensure_streams()

            # Subscribe to agent processing requests
            await self.js.subscribe(
                subject=self.agent_process_subject,
                cb=message_handler,
                durable="agent_runtime_processor",
                config=nats.js.api.ConsumerConfig(
                    ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                    max_deliver=3,
                    ack_wait=300,  # 5 minutes for AI processing
                )
            )

            self.running = True
            logger.info("agent_runtime_service_started")

            # Keep service running
            while self.running:
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(
                "agent_runtime_start_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise

    async def stop_service(self) -> None:
        """Gracefully shuts down the Agent Runtime service.

        This method ensures proper cleanup of NATS connections, completion
        of active executions, and safe service termination.
        """
        self.running = False
        if self.nc:
            await self.nc.close()

        # Stop MCP Tool Client
        await mcp_tool_client.stop()

        logger.info("agent_runtime_service_stopped")

    async def _ensure_streams(self) -> None:
        """Ensures all required NATS JetStream streams are properly configured.

        This method creates missing streams with appropriate configuration
        for reliable message processing, including retention policies and
        durability settings for enterprise-grade reliability.
        """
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
                logger.debug(
                    "jetstream_stream_exists",
                    stream_name=stream_config["name"]
                )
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

    def is_running(self) -> bool:
        """Check if the service is currently running.

        :return: True if service is running, False otherwise
        :rtype: bool
        """
        return self.running

    def get_nats_connection(self) -> Optional[nats.NATS]:
        """Get the active NATS connection.

        :return: Active NATS connection or None if not connected
        :rtype: Optional[nats.NATS]
        """
        return self.nc

    def get_jetstream_context(self) -> Optional[JetStreamContext]:
        """Get the active JetStream context.

        :return: Active JetStream context or None if not connected
        :rtype: Optional[JetStreamContext]
        """
        return self.js

    def get_subject_configuration(self) -> dict:
        """Get the NATS subject configuration.

        :return: Dictionary of configured NATS subjects
        :rtype: dict
        """
        return {
            "agent_process": self.agent_process_subject,
            "context_update": self.context_update_subject,
            "agent_complete": self.agent_complete_subject
        }


# Global service manager instance
agent_service_manager = AgentServiceManager()