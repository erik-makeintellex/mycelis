"""
QA Agent Stub Service
Simulates a Quality Assurance agent for testing NATS communication
"""

import asyncio
import logging
from typing import Optional
import nats
from nats.js import JetStreamContext

from app.schemas.messaging import (
    MessageEnvelope,
    ReviewRequestMessage,
    ReviewResponseMessage,
    AgentReadyMessage,
    parse_message,
    create_envelope
)

logger = logging.getLogger(__name__)

class QAAgentStubService:
    """Stub service that simulates QA agent behavior"""

    def __init__(self, nats_url: str = "nats://localhost:4222", nats_domain: str = "mycelis-app"):
        self.nats_url = nats_url
        self.nats_domain = nats_domain
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.service_id = f"{nats_domain}.qa_agent_stub"
        self.running = False

    async def connect(self):
        """Connect to NATS server"""
        try:
            self.nc = await nats.connect(self.nats_url)
            self.js = self.nc.jetstream()
            logger.info(f"QA Agent Stub connected to NATS at {self.nats_url}")
        except Exception as e:
            logger.error(f"Failed to connect to NATS: {e}")
            raise

    async def disconnect(self):
        """Disconnect from NATS server"""
        if self.nc:
            await self.nc.close()
            logger.info("QA Agent Stub disconnected from NATS")

    async def setup_subscriptions(self):
        """Set up NATS subscriptions for review requests"""
        if not self.nc:
            raise RuntimeError("Not connected to NATS")

        # Subscribe to quality review requests with domain prefix
        subject = f"{self.nats_domain}.quality.review.request"
        await self.nc.subscribe(
            subject,
            cb=self._handle_review_request
        )

        logger.info("QA Agent Stub subscriptions established")

    async def _handle_review_request(self, msg):
        """Handle quality review request"""
        try:
            # Parse the message envelope
            envelope_data = msg.data.decode('utf-8')
            import json
            envelope_dict = json.loads(envelope_data)
            envelope = MessageEnvelope(**envelope_dict)

            # Parse the review request message
            review_request = parse_message(envelope)
            if not isinstance(review_request, ReviewRequestMessage):
                logger.error(f"Invalid message type for review request: {type(review_request)}")
                return

            logger.info(f"Received review request for artifact: {review_request.artifact_id}")
            logger.info(f"Review type: {review_request.review_type}")
            logger.info(f"Context: {review_request.context}")

            # Simulate review process
            await self._simulate_review_process(envelope.sender_id, review_request)

        except Exception as e:
            logger.error(f"Error handling review request: {e}")

    async def _simulate_review_process(self, requesting_agent: str, review_request: ReviewRequestMessage):
        """Simulate the QA review process"""
        # Log the start of review
        logger.info(f"Starting review process for artifact: {review_request.artifact_id}")

        # Simulate review time (5 seconds as specified)
        await asyncio.sleep(5)

        # Create review response with approval
        review_response = ReviewResponseMessage(
            request_id=review_request.artifact_id,  # Using artifact_id as request_id
            reviewer_id=self.service_id,
            review_status="approved",
            feedback="Automated review passed. All acceptance criteria validated successfully.",
            issues_found=None,
            recommendations=[
                "Consider adding additional edge case tests",
                "Ensure performance benchmarks are documented"
            ]
        )

        # Create envelope for response
        envelope = create_envelope(
            sender_id=self.service_id,
            message_type="REVIEW_RESPONSE",
            payload=review_response
        )

        # Publish response to requesting agent's response channel with domain prefix
        response_subject = f"{self.nats_domain}.quality.review.response.{requesting_agent}"
        await self.nc.publish(
            response_subject,
            envelope.model_dump_json().encode('utf-8')
        )

        logger.info(f"Review completed and response sent to {requesting_agent}")

    async def start(self):
        """Start the QA agent stub service"""
        await self.connect()
        await self.setup_subscriptions()
        self.running = True

        logger.info("QA Agent Stub Service started")

        # Publish service ready notification
        ready_message = AgentReadyMessage(
            agent_id=self.service_id,
            agent_type="role_based",
            specialization="quality_assurance",
            available_capabilities=[
                "code_review",
                "ui_review",
                "integration_test",
                "requirement_check",
                "accessibility_audit",
                "performance_validation"
            ],
            max_concurrent_tasks=5,
            status="ready"
        )

        envelope = create_envelope(
            sender_id=self.service_id,
            message_type="AGENT_READY",
            payload=ready_message
        )

        subject = f"{self.nats_domain}.agents.lifecycle.ready"
        await self.nc.publish(
            subject,
            envelope.model_dump_json().encode('utf-8')
        )

    async def stop(self):
        """Stop the QA agent stub service"""
        self.running = False
        await self.disconnect()
        logger.info("QA Agent Stub Service stopped")

    async def run(self):
        """Run the service (blocks until stopped)"""
        await self.start()
        try:
            while self.running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
        finally:
            await self.stop()

# Service entry point
async def main():
    """Main entry point for the QA agent stub service"""
    qa_agent = QAAgentStubService()
    await qa_agent.run()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())