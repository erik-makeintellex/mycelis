"""
Guardian Service - Main Entry Point for Guardian Agent System.

This module provides the primary service interface for the Guardian Agent system,
orchestrating message monitoring, validation, and audit logging through specialized
components that maintain the 250-line architectural compliance.
"""

import asyncio
from typing import Optional

import nats
from nats.js import JetStreamContext

from app.core.config import settings
from app.core.logging import get_logger
from app.services.guardian_subscriber import GuardianSubscriber
from app.services.guardian_validator import GuardianValidator
from app.services.guardian_logger import GuardianLogger

logger = get_logger(__name__)


class GuardianService:
    """Main Guardian Service for inter-agent communication monitoring.

    This service orchestrates the Guardian Agent system by coordinating specialized
    components for NATS subscription, message validation, and audit logging. Each
    component maintains single responsibility and architectural compliance.

    Core Responsibilities:
    1. Service lifecycle management and coordination
    2. Component initialization and dependency injection
    3. NATS connection management
    4. Graceful shutdown and cleanup
    5. Health monitoring and status reporting

    Architecture:
    - Orchestrates GuardianSubscriber for NATS message handling
    - Coordinates GuardianValidator for security validation
    - Manages GuardianLogger for audit trail generation
    - Maintains service lifecycle and health status
    """

    def __init__(self):
        """Initialize the Guardian Service."""
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False

        # Initialize specialized components
        self.subscriber = GuardianSubscriber()
        self.validator = GuardianValidator()
        self.logger = GuardianLogger()

        # Service configuration
        self.monitor_subjects = ["mycelis.teams.>"]
        self.consumer_name = "guardian_agent_monitor"

    async def start_service(self) -> None:
        """Start the Guardian Service with all components.

        Initializes NATS connection, sets up specialized components, and begins
        monitoring inter-agent communications for security and audit purposes.

        :raises Exception: If service initialization fails
        """
        try:
            logger.info("guardian_service_starting")

            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()

            # Initialize components with dependencies
            await self.logger.initialize()
            await self.validator.initialize()
            await self.subscriber.initialize(
                nc=self.nc,
                js=self.js,
                validator=self.validator,
                logger=self.logger,
                subjects=self.monitor_subjects,
                consumer_name=self.consumer_name
            )

            self.running = True
            logger.info("guardian_service_started",
                       monitored_subjects=self.monitor_subjects)

            # Keep service running
            while self.running:
                await asyncio.sleep(1)

        except Exception as e:
            logger.error("guardian_service_start_failed", error=str(e))
            raise

    async def stop_service(self) -> None:
        """Stop the Guardian Service gracefully."""
        self.running = False

        # Stop components in reverse order
        if self.subscriber:
            await self.subscriber.stop()

        if self.nc:
            await self.nc.close()

        logger.info("guardian_service_stopped")

    def is_running(self) -> bool:
        """Check if the Guardian Service is currently running.

        :return: True if service is active, False otherwise
        """
        return self.running

    def get_status(self) -> dict:
        """Get comprehensive Guardian Service status.

        :return: Service status information
        """
        return {
            "service": "guardian_service",
            "status": "running" if self.running else "stopped",
            "nats_connected": self.nc is not None and not self.nc.is_closed,
            "components": {
                "subscriber": self.subscriber.get_status(),
                "validator": self.validator.get_status(),
                "logger": self.logger.get_status()
            },
            "monitored_subjects": self.monitor_subjects
        }

    async def get_recent_audit_entries(self, limit: int = 100) -> list:
        """Retrieve recent audit log entries.

        :param limit: Maximum number of entries to return
        :return: List of recent audit entries
        """
        return await self.logger.get_recent_entries(limit)


# Global Guardian Service instance
guardian_service = GuardianService()