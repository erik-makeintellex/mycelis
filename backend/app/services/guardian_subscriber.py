"""
Guardian Subscriber - NATS Message Subscription and Processing.

This module handles all NATS subscription logic for the Guardian Agent system,
including durable consumer setup, message handling, and stream management.
Maintains architectural compliance with single-responsibility design.
"""

import asyncio
import json
from datetime import datetime
from typing import Optional, List

import nats
from nats.js import JetStreamContext

from app.core.logging import get_logger

logger = get_logger(__name__)


class GuardianSubscriber:
    """NATS subscription handler for Guardian Agent monitoring.

    This component manages all NATS-related operations for the Guardian system,
    including stream setup, durable consumer configuration, and message processing
    coordination. It maintains strict architectural compliance by focusing solely
    on NATS communication concerns.

    Core Responsibilities:
    1. NATS stream configuration and management
    2. Durable consumer setup and maintenance
    3. Message reception and routing to validation
    4. Subscription lifecycle management
    5. Error handling and message acknowledgment

    Architecture:
    - Single responsibility: NATS communication only
    - Delegates validation to GuardianValidator
    - Delegates logging to GuardianLogger
    - Maintains reliable message processing patterns
    """

    def __init__(self):
        """Initialize the Guardian Subscriber."""
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.validator = None
        self.logger = None
        self.running = False
        self.subjects: List[str] = []
        self.consumer_name = ""
        self.messages_processed = 0

    async def initialize(self, nc: nats.NATS, js: JetStreamContext,
                        validator, logger, subjects: List[str], consumer_name: str) -> None:
        """Initialize the subscriber with dependencies.

        :param nc: NATS connection
        :param js: JetStream context
        :param validator: Guardian validator instance
        :param logger: Guardian logger instance
        :param subjects: List of subjects to monitor
        :param consumer_name: Durable consumer name
        """
        self.nc = nc
        self.js = js
        self.validator = validator
        self.logger = logger
        self.subjects = subjects
        self.consumer_name = consumer_name

        # Ensure required streams exist
        await self._ensure_streams()

        # Set up durable consumers
        await self._setup_consumers()

        self.running = True
        logger.info("guardian_subscriber_initialized",
                   subjects=subjects,
                   consumer_name=consumer_name)

    async def stop(self) -> None:
        """Stop the subscriber gracefully."""
        self.running = False
        logger.info("guardian_subscriber_stopped",
                   messages_processed=self.messages_processed)

    async def _ensure_streams(self) -> None:
        """Ensure required NATS streams exist for monitoring."""
        try:
            # Check if TEAMS stream exists
            try:
                await self.js.stream_info("TEAMS")
                logger.debug("guardian_stream_exists", stream_name="TEAMS")
            except:
                # Create TEAMS stream if it doesn't exist
                await self.js.add_stream(
                    name="TEAMS",
                    subjects=["mycelis.teams.>"],
                    retention="workqueue",
                    max_age=7 * 24 * 60 * 60,  # 7 days retention
                )
                logger.info("guardian_stream_created", stream_name="TEAMS")

        except Exception as e:
            logger.error("guardian_stream_setup_failed", error=str(e))
            raise

    async def _setup_consumers(self) -> None:
        """Set up durable consumers for reliable message processing."""
        for subject_pattern in self.subjects:
            try:
                await self.js.subscribe(
                    subject=subject_pattern,
                    cb=self._message_handler,
                    durable=self.consumer_name,
                    config=nats.js.api.ConsumerConfig(
                        ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                        max_deliver=3,
                        ack_wait=60,  # 1 minute for audit processing
                        deliver_policy=nats.js.api.DeliverPolicy.ALL,
                    )
                )
                logger.info(
                    "guardian_consumer_subscribed",
                    subject_pattern=subject_pattern,
                    consumer_name=self.consumer_name
                )
            except Exception as e:
                logger.error(
                    "guardian_consumer_setup_failed",
                    subject_pattern=subject_pattern,
                    error=str(e)
                )
                raise

    async def _message_handler(self, msg) -> None:
        """Handle intercepted inter-agent messages.

        Processes incoming messages through validation and logging pipeline.

        :param msg: NATS message containing inter-agent communication
        """
        try:
            # Parse message data
            message_data = json.loads(msg.data.decode())

            # Create audit context
            audit_context = {
                "timestamp": datetime.utcnow().isoformat(),
                "subject": msg.subject,
                "message_data": message_data,
                "message_size_bytes": len(msg.data),
                "sequence": getattr(msg, 'sequence', None),
                "headers": dict(msg.headers) if msg.headers else {}
            }

            # Validate message through validator
            validation_result = await self.validator.validate_message(audit_context)

            # Log through logger
            await self.logger.log_audit_entry(audit_context, validation_result)

            # Acknowledge message processing
            await msg.ack()

            self.messages_processed += 1

            logger.debug(
                "guardian_message_processed",
                subject=msg.subject,
                validation_status=validation_result.get("status"),
                messages_total=self.messages_processed
            )

        except Exception as e:
            logger.error(
                "guardian_message_processing_failed",
                subject=msg.subject if hasattr(msg, 'subject') else "unknown",
                error=str(e)
            )
            # Still acknowledge to prevent message replay
            await msg.ack()

    def get_status(self) -> dict:
        """Get subscriber status information.

        :return: Subscriber status details
        """
        return {
            "component": "guardian_subscriber",
            "running": self.running,
            "messages_processed": self.messages_processed,
            "subjects_monitored": self.subjects,
            "consumer_name": self.consumer_name,
            "nats_connected": self.nc is not None and not self.nc.is_closed
        }