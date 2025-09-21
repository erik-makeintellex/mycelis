"""
Gateway Subscriber - NATS Subscription for External Agent Requests.

This module handles NATS subscription logic for the External Agent Gateway,
including stream setup, message processing, and request routing to external
AI providers through the gateway infrastructure.
"""

import asyncio
import json
from datetime import datetime
from typing import Optional, List

import nats
from nats.js import JetStreamContext

from app.core.logging import get_logger

logger = get_logger(__name__)


class GatewaySubscriber:
    """NATS subscription handler for External Agent Gateway.

    This component manages NATS operations for the Gateway system, including
    stream setup, durable consumer configuration, and message routing to
    transformation and API client components. Maintains architectural
    compliance with focused subscription responsibilities.

    Core Responsibilities:
    1. NATS stream configuration for gateway operations
    2. Durable consumer setup and maintenance
    3. Message reception and routing to processing pipeline
    4. Request coordination between components
    5. Error handling and response publishing

    Architecture:
    - Single responsibility: NATS gateway communication
    - Delegates transformation to MCPTransformer
    - Delegates API calls to ExternalAPIClient
    - Coordinates credential retrieval through CredentialManager
    """

    def __init__(self):
        """Initialize the Gateway Subscriber."""
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.transformer = None
        self.api_client = None
        self.credential_manager = None
        self.running = False
        self.subjects: List[str] = []
        self.consumer_name = ""
        self.requests_processed = 0

    async def initialize(self, nc: nats.NATS, js: JetStreamContext,
                        transformer, api_client, credential_manager,
                        subjects: List[str], consumer_name: str) -> None:
        """Initialize the subscriber with dependencies."""
        self.nc = nc
        self.js = js
        self.transformer = transformer
        self.api_client = api_client
        self.credential_manager = credential_manager
        self.subjects = subjects
        self.consumer_name = consumer_name

        # Ensure required streams exist
        await self._ensure_streams()

        # Set up durable consumers
        await self._setup_consumers()

        self.running = True
        logger.info("gateway_subscriber_initialized",
                   subjects=subjects,
                   consumer_name=consumer_name)

    async def stop(self) -> None:
        """Stop the subscriber gracefully."""
        self.running = False
        logger.info("gateway_subscriber_stopped",
                   requests_processed=self.requests_processed)

    async def _ensure_streams(self) -> None:
        """Ensure required NATS streams exist for gateway operations."""
        streams = [
            ("GATEWAY", ["mycelis.gateway.>"], 3600),
            ("TASKS", ["mycelis.tasks.>"], 24 * 60 * 60)
        ]

        for name, subjects, max_age in streams:
            try:
                await self.js.stream_info(name)
            except:
                await self.js.add_stream(
                    name=name,
                    subjects=subjects,
                    retention="workqueue",
                    max_age=max_age
                )
                logger.info("gateway_stream_created", stream_name=name)

    async def _setup_consumers(self) -> None:
        """Set up durable consumers for gateway request processing."""
        for subject_pattern in self.subjects:
            try:
                await self.js.subscribe(
                    subject=subject_pattern,
                    cb=self._request_handler,
                    durable=self.consumer_name,
                    config=nats.js.api.ConsumerConfig(
                        ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                        max_deliver=3,
                        ack_wait=120,  # 2 minutes for external API processing
                        deliver_policy=nats.js.api.DeliverPolicy.ALL,
                    )
                )
                logger.info(
                    "gateway_consumer_subscribed",
                    subject_pattern=subject_pattern,
                    consumer_name=self.consumer_name
                )
            except Exception as e:
                logger.error(
                    "gateway_consumer_setup_failed",
                    subject_pattern=subject_pattern,
                    error=str(e)
                )
                raise

    async def _request_handler(self, msg) -> None:
        """Handle gateway requests for external AI providers."""
        start_time = datetime.utcnow()

        try:
            # Parse gateway request
            request_data = json.loads(msg.data.decode())

            provider_id = request_data.get("provider_id")
            mcp_document = request_data.get("mcp_document")
            task_id = request_data.get("task_id")

            logger.info(
                "gateway_request_received",
                provider_id=provider_id,
                task_id=task_id,
                subject=msg.subject
            )

            # Get provider credentials
            provider_info = await self.credential_manager.get_provider_info(provider_id)
            if not provider_info:
                raise ValueError(f"Provider not found: {provider_id}")

            # Transform MCP to external format
            external_request = await self.transformer.mcp_to_external(
                mcp_document, provider_info
            )

            # Make external API call
            api_response = await self.api_client.call_external_api(
                external_request, provider_info
            )

            # Transform response back to MCP
            mcp_response = await self.transformer.external_to_mcp(
                api_response, request_data, provider_info
            )

            # Publish response
            await self._publish_response(task_id, {
                "success": True,
                "response_data": mcp_response,
                "provider_id": provider_id
            })

            await msg.ack()
            self.requests_processed += 1

            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            logger.info(
                "gateway_request_completed",
                provider_id=provider_id,
                task_id=task_id,
                processing_time_ms=int(processing_time)
            )

        except Exception as e:
            logger.error(
                "gateway_request_failed",
                error=str(e),
                subject=msg.subject
            )

            # Publish error response
            try:
                request_data = json.loads(msg.data.decode())
                task_id = request_data.get("task_id")
                if task_id:
                    await self._publish_response(task_id, {
                        "success": False,
                        "error_message": str(e)
                    })
            except:
                pass

            await msg.ack()

    async def _publish_response(self, task_id: str, response_data: dict) -> None:
        """Publish gateway response to task completion subject."""
        try:
            response_message = {
                "task_id": task_id,
                "event_type": "context_updated",
                "timestamp": datetime.utcnow().isoformat(),
                "updated_by": "external_gateway",
                "context": {"gateway_response": response_data}
            }

            await self.js.publish(
                subject="mycelis.tasks.turn.complete",
                payload=json.dumps(response_message).encode('utf-8')
            )

            logger.debug("gateway_response_published", task_id=task_id)

        except Exception as e:
            logger.error("gateway_response_publish_failed",
                        task_id=task_id, error=str(e))

    def get_status(self) -> dict:
        """Get subscriber status information."""
        return {
            "component": "gateway_subscriber",
            "running": self.running,
            "requests_processed": self.requests_processed,
            "subjects_monitored": self.subjects,
            "consumer_name": self.consumer_name,
            "nats_connected": self.nc is not None and not self.nc.is_closed
        }