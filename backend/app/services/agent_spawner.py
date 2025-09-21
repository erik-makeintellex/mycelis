"""
Agent Spawner Service
Listens for agent spawn requests on NATS and manages agent lifecycle
"""

import asyncio
import logging
from typing import Optional
import nats
from nats.js import JetStreamContext

from app.schemas.messaging import (
    MessageEnvelope,
    SpawnAgentMessage,
    AgentReadyMessage,
    parse_message,
    create_envelope
)

logger = logging.getLogger(__name__)

class AgentSpawnerService:
    """Service that handles agent spawning requests"""

    def __init__(self, nats_url: str = "nats://localhost:4222", nats_domain: str = "mycelis-app"):
        self.nats_url = nats_url
        self.nats_domain = nats_domain
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.service_id = f"{nats_domain}.agent_spawner"
        self.running = False

    async def connect(self):
        """Connect to NATS server"""
        try:
            self.nc = await nats.connect(self.nats_url)
            self.js = self.nc.jetstream()
            logger.info(f"Agent Spawner connected to NATS at {self.nats_url}")
        except Exception as e:
            logger.error(f"Failed to connect to NATS: {e}")
            raise

    async def disconnect(self):
        """Disconnect from NATS server"""
        if self.nc:
            await self.nc.close()
            logger.info("Agent Spawner disconnected from NATS")

    async def setup_subscriptions(self):
        """Set up NATS subscriptions for agent spawning"""
        if not self.nc:
            raise RuntimeError("Not connected to NATS")

        # Subscribe to agent spawn requests with domain prefix
        subject = f"{self.nats_domain}.agents.lifecycle.spawn"
        await self.nc.subscribe(
            subject,
            cb=self._handle_spawn_request
        )

        logger.info("Agent Spawner subscriptions established")

    async def _handle_spawn_request(self, msg):
        """Handle agent spawn request"""
        try:
            # Parse the message envelope
            envelope_data = msg.data.decode('utf-8')
            import json
            envelope_dict = json.loads(envelope_data)
            envelope = MessageEnvelope(**envelope_dict)

            # Parse the spawn message
            spawn_message = parse_message(envelope)
            if not isinstance(spawn_message, SpawnAgentMessage):
                logger.error(f"Invalid message type for spawn request: {type(spawn_message)}")
                return

            logger.info(f"Spawning new agent with specialization: {spawn_message.specialization}")
            logger.info(f"Agent type: {spawn_message.agent_type}")
            logger.info(f"Initial task: {spawn_message.initial_task}")
            logger.info(f"Required capabilities: {spawn_message.required_capabilities}")

            # TODO: In the future, this will trigger dynamic agent creation
            # For now, we simulate the spawning process
            await self._simulate_agent_spawn(spawn_message)

        except Exception as e:
            logger.error(f"Error handling spawn request: {e}")

    async def _simulate_agent_spawn(self, spawn_request: SpawnAgentMessage):
        """Simulate agent spawning process"""
        # Simulate some processing time
        await asyncio.sleep(1)

        # Generate a simulated agent ID
        import uuid
        agent_id = f"{spawn_request.specialization.lower().replace(' ', '_')}_{str(uuid.uuid4())[:8]}"

        # Create agent ready message
        ready_message = AgentReadyMessage(
            agent_id=agent_id,
            agent_type=spawn_request.agent_type,
            specialization=spawn_request.specialization,
            available_capabilities=spawn_request.required_capabilities,
            max_concurrent_tasks=1,
            status="ready"
        )

        # Create envelope and publish ready message
        envelope = create_envelope(
            sender_id=agent_id,
            message_type="AGENT_READY",
            payload=ready_message
        )

        # Publish to the agents.lifecycle.ready subject with domain prefix
        subject = f"{self.nats_domain}.agents.lifecycle.ready"
        await self.nc.publish(
            subject,
            envelope.model_dump_json().encode('utf-8')
        )

        logger.info(f"Agent {agent_id} spawned and ready")

    async def start(self):
        """Start the agent spawner service"""
        await self.connect()
        await self.setup_subscriptions()
        self.running = True

        logger.info("Agent Spawner Service started")

        # Publish service ready notification
        ready_message = AgentReadyMessage(
            agent_id=self.service_id,
            agent_type="service",
            specialization="agent_spawning",
            available_capabilities=["spawn_agents", "manage_agent_lifecycle"],
            max_concurrent_tasks=10,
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
        """Stop the agent spawner service"""
        self.running = False
        await self.disconnect()
        logger.info("Agent Spawner Service stopped")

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
    """Main entry point for the agent spawner service"""
    spawner = AgentSpawnerService()
    await spawner.run()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())