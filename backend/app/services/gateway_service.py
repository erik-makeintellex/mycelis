"""
Gateway Service - Main Entry Point for External Agent Gateway System.

This module provides the primary service interface for the External Agent Gateway,
orchestrating external API communication through specialized components that
maintain architectural compliance with the 250-line limit.
"""

import asyncio
from typing import Optional

import nats
from nats.js import JetStreamContext

from app.core.config import settings
from app.core.logging import get_logger
from app.services.gateway_subscriber import GatewaySubscriber
from app.services.mcp_transformer import MCPTransformer
from app.services.api_client import ExternalAPIClient
from app.services.credential_manager import CredentialManager

logger = get_logger(__name__)


class GatewayService:
    """Main Gateway Service for external AI provider integration.

    This service orchestrates the External Agent Gateway system by coordinating
    specialized components for NATS subscription, MCP transformation, API
    communication, and credential management. Each component maintains single
    responsibility and architectural compliance.

    Core Responsibilities:
    1. Service lifecycle management and coordination
    2. Component initialization and dependency injection
    3. NATS connection management for gateway operations
    4. Graceful shutdown and cleanup procedures
    5. Health monitoring and status reporting

    Architecture:
    - Orchestrates GatewaySubscriber for NATS message handling
    - Coordinates MCPTransformer for format conversion
    - Manages ExternalAPIClient for provider communication
    - Controls CredentialManager for secure key management
    """

    def __init__(self):
        """Initialize the Gateway Service."""
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False

        # Initialize specialized components
        self.subscriber = GatewaySubscriber()
        self.transformer = MCPTransformer()
        self.api_client = ExternalAPIClient()
        self.credential_manager = CredentialManager()

        # Gateway configuration
        self.gateway_subjects = ["mycelis.gateway.request.*"]
        self.consumer_name = "external_gateway_processor"

    async def start_service(self) -> None:
        """Start the Gateway Service with all components.

        Initializes NATS connection, sets up specialized components, and begins
        processing external agent requests for AI provider integration.

        :raises Exception: If service initialization fails
        """
        try:
            logger.info("gateway_service_starting")

            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()

            # Initialize components with dependencies
            await self.credential_manager.initialize()
            await self.api_client.initialize()
            await self.transformer.initialize()
            await self.subscriber.initialize(
                nc=self.nc,
                js=self.js,
                transformer=self.transformer,
                api_client=self.api_client,
                credential_manager=self.credential_manager,
                subjects=self.gateway_subjects,
                consumer_name=self.consumer_name
            )

            self.running = True
            logger.info("gateway_service_started",
                       monitored_subjects=self.gateway_subjects)

            # Keep service running
            while self.running:
                await asyncio.sleep(1)

        except Exception as e:
            logger.error("gateway_service_start_failed", error=str(e))
            raise

    async def stop_service(self) -> None:
        """Stop the Gateway Service gracefully."""
        self.running = False

        # Stop components in reverse order
        if self.subscriber:
            await self.subscriber.stop()

        if self.api_client:
            await self.api_client.stop()

        if self.nc:
            await self.nc.close()

        logger.info("gateway_service_stopped")

    def is_running(self) -> bool:
        """Check if the Gateway Service is currently running."""
        return self.running

    def get_status(self) -> dict:
        """Get comprehensive Gateway Service status."""
        return {
            "service": "gateway_service",
            "status": "running" if self.running else "stopped",
            "nats_connected": self.nc is not None and not self.nc.is_closed,
            "components": {
                "subscriber": self.subscriber.get_status(),
                "transformer": self.transformer.get_status(),
                "api_client": self.api_client.get_status(),
                "credential_manager": self.credential_manager.get_status()
            },
            "monitored_subjects": self.gateway_subjects
        }


# Global Gateway Service instance
gateway_service = GatewayService()