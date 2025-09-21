"""
Integration tests for NATS communication between agents
Tests the Agent Spawner and QA Agent Stub services
"""

import pytest
import pytest_asyncio
import asyncio
import json
import logging
from unittest.mock import AsyncMock, patch
import nats

from app.schemas.messaging import (
    MessageEnvelope,
    SpawnAgentMessage,
    ReviewRequestMessage,
    ReviewResponseMessage,
    AcceptanceCriteria,
    AgentReadyMessage,
    create_envelope,
    parse_message
)
from app.services.agent_spawner import AgentSpawnerService
from app.services.qa_agent_stub import QAAgentStubService

# Configure logging for tests
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@pytest_asyncio.fixture
async def nats_connection():
    """Fixture providing NATS connection for tests"""
    try:
        nc = await nats.connect("nats://localhost:4222")
        yield nc
        await nc.close()
    except Exception as e:
        pytest.skip(f"NATS server not available: {e}")

@pytest_asyncio.fixture
async def agent_spawner():
    """Fixture providing Agent Spawner service"""
    spawner = AgentSpawnerService(nats_domain="mycelis-test")
    try:
        await spawner.start()
        yield spawner
    finally:
        await spawner.stop()

@pytest_asyncio.fixture
async def qa_agent_stub():
    """Fixture providing QA Agent Stub service"""
    qa_agent = QAAgentStubService(nats_domain="mycelis-test")
    try:
        await qa_agent.start()
        yield qa_agent
    finally:
        await qa_agent.stop()

class TestAgentSpawnerIntegration:
    """Integration tests for Agent Spawner service"""

    @pytest.mark.asyncio
    async def test_spawn_agent_request_handling(self, nats_connection, agent_spawner):
        """Test that Agent Spawner correctly handles spawn requests"""

        # Create a spawn agent message
        spawn_message = SpawnAgentMessage(
            agent_type="task_specialized",
            specialization="UI Component Builder",
            initial_task="Build user authentication components",
            required_capabilities=["react", "typescript", "tailwind", "form_validation"],
            collaboration_requirements=["UI Designer", "Backend Developer"],
            priority="high"
        )

        # Create message envelope
        envelope = create_envelope(
            sender_id="test_orchestrator",
            message_type="SPAWN_AGENT",
            payload=spawn_message
        )

        # Set up a subscriber to capture the agent ready response
        ready_messages = []

        async def ready_handler(msg):
            data = json.loads(msg.data.decode('utf-8'))
            ready_messages.append(data)

        await nats_connection.subscribe("mycelis-test.agents.lifecycle.ready", cb=ready_handler)

        # Publish the spawn request
        await nats_connection.publish(
            "mycelis-test.agents.lifecycle.spawn",
            envelope.model_dump_json().encode('utf-8')
        )

        # Wait for the response
        await asyncio.sleep(2)

        # Verify we received at least one ready message
        assert len(ready_messages) >= 1

        # Find the agent ready message (filter out service ready messages)
        agent_ready = None
        for msg in ready_messages:
            envelope_data = MessageEnvelope(**msg)
            ready_msg = parse_message(envelope_data)
            if isinstance(ready_msg, AgentReadyMessage) and "ui_component_builder" in ready_msg.agent_id:
                agent_ready = ready_msg
                break

        assert agent_ready is not None
        assert agent_ready.specialization == "UI Component Builder"
        assert agent_ready.agent_type == "task_specialized"
        assert "react" in agent_ready.available_capabilities

    @pytest.mark.asyncio
    async def test_agent_spawner_service_startup(self, nats_connection):
        """Test that Agent Spawner announces itself when starting"""

        ready_messages = []

        async def ready_handler(msg):
            data = json.loads(msg.data.decode('utf-8'))
            ready_messages.append(data)

        await nats_connection.subscribe("mycelis-test.agents.lifecycle.ready", cb=ready_handler)

        # Start the agent spawner
        spawner = AgentSpawnerService(nats_domain="mycelis-test")
        await spawner.start()

        # Wait for startup message
        await asyncio.sleep(1)

        # Verify service announced itself
        assert len(ready_messages) >= 1

        service_ready = None
        for msg in ready_messages:
            envelope_data = MessageEnvelope(**msg)
            ready_msg = parse_message(envelope_data)
            if isinstance(ready_msg, AgentReadyMessage) and ready_msg.agent_id == "mycelis-test.agent_spawner":
                service_ready = ready_msg
                break

        assert service_ready is not None
        assert service_ready.specialization == "agent_spawning"
        assert "spawn_agents" in service_ready.available_capabilities

        await spawner.stop()

class TestQAAgentStubIntegration:
    """Integration tests for QA Agent Stub service"""

    @pytest.mark.asyncio
    async def test_review_request_handling(self, nats_connection, qa_agent_stub):
        """Test that QA Agent correctly handles review requests"""

        # Create a review request message
        acceptance_criteria = [
            AcceptanceCriteria(
                criteria_id="AC001",
                description="Component renders without errors",
                validation_method="unit_test",
                success_criteria="All tests pass"
            ),
            AcceptanceCriteria(
                criteria_id="AC002",
                description="Component is accessible",
                validation_method="accessibility_audit",
                success_criteria="WCAG 2.1 AA compliance"
            )
        ]

        review_request = ReviewRequestMessage(
            artifact_id="login_component_v1",
            review_type="ui_review",
            reviewer_requirements=["accessibility_expert", "ui_designer"],
            context="Login component for user authentication flow",
            acceptance_criteria=acceptance_criteria
        )

        # Create message envelope
        envelope = create_envelope(
            sender_id="ui_builder_001",
            message_type="REVIEW_REQUEST",
            payload=review_request
        )

        # Set up subscriber to capture review response
        review_responses = []

        async def response_handler(msg):
            data = json.loads(msg.data.decode('utf-8'))
            review_responses.append(data)

        await nats_connection.subscribe(
            "mycelis-test.quality.review.response.ui_builder_001",
            cb=response_handler
        )

        # Publish the review request
        await nats_connection.publish(
            "mycelis-test.quality.review.request",
            envelope.model_dump_json().encode('utf-8')
        )

        # Wait for the review process (5 seconds + buffer)
        await asyncio.sleep(6)

        # Verify we received a response
        assert len(review_responses) == 1

        # Parse and validate the response
        response_envelope = MessageEnvelope(**review_responses[0])
        review_response = parse_message(response_envelope)

        assert isinstance(review_response, ReviewResponseMessage)
        assert review_response.request_id == "login_component_v1"
        assert review_response.reviewer_id == "mycelis-test.qa_agent_stub"
        assert review_response.review_status == "approved"
        assert "Automated review passed" in review_response.feedback
        assert review_response.recommendations is not None

    @pytest.mark.asyncio
    async def test_qa_agent_service_startup(self, nats_connection):
        """Test that QA Agent announces itself when starting"""

        ready_messages = []

        async def ready_handler(msg):
            data = json.loads(msg.data.decode('utf-8'))
            ready_messages.append(data)

        await nats_connection.subscribe("mycelis-test.agents.lifecycle.ready", cb=ready_handler)

        # Start the QA agent
        qa_agent = QAAgentStubService(nats_domain="mycelis-test")
        await qa_agent.start()

        # Wait for startup message
        await asyncio.sleep(1)

        # Verify service announced itself
        assert len(ready_messages) >= 1

        service_ready = None
        for msg in ready_messages:
            envelope_data = MessageEnvelope(**msg)
            ready_msg = parse_message(envelope_data)
            if isinstance(ready_msg, AgentReadyMessage) and ready_msg.agent_id == "mycelis-test.qa_agent_stub":
                service_ready = ready_msg
                break

        assert service_ready is not None
        assert service_ready.specialization == "quality_assurance"
        assert "code_review" in service_ready.available_capabilities
        assert "accessibility_audit" in service_ready.available_capabilities

        await qa_agent.stop()

class TestEndToEndNATSFlow:
    """End-to-end integration tests"""

    @pytest.mark.asyncio
    async def test_complete_agent_workflow(self, nats_connection):
        """Test complete workflow: spawn agent -> agent reviews -> QA approves"""

        # Track all messages
        all_messages = []

        async def message_handler(msg):
            data = json.loads(msg.data.decode('utf-8'))
            all_messages.append({
                'subject': msg.subject,
                'data': data
            })

        # Subscribe to all relevant subjects
        await nats_connection.subscribe("mycelis-test.agents.lifecycle.>", cb=message_handler)
        await nats_connection.subscribe("mycelis-test.quality.review.>", cb=message_handler)

        # Start both services
        spawner = AgentSpawnerService(nats_domain="mycelis-test")
        qa_agent = QAAgentStubService(nats_domain="mycelis-test")

        await spawner.start()
        await qa_agent.start()

        # Wait for services to announce themselves
        await asyncio.sleep(1)

        # Step 1: Request agent spawn
        spawn_message = SpawnAgentMessage(
            agent_type="role_based",
            specialization="Frontend Developer",
            initial_task="Implement authentication UI",
            required_capabilities=["react", "typescript", "testing"],
            priority="medium"
        )

        spawn_envelope = create_envelope(
            sender_id="test_orchestrator",
            message_type="SPAWN_AGENT",
            payload=spawn_message
        )

        await nats_connection.publish(
            "mycelis-test.agents.lifecycle.spawn",
            spawn_envelope.model_dump_json().encode('utf-8')
        )

        # Wait for agent to be spawned
        await asyncio.sleep(2)

        # Step 2: Request review from the spawned agent
        review_request = ReviewRequestMessage(
            artifact_id="auth_ui_component",
            review_type="code_review",
            reviewer_requirements=["typescript", "react"],
            context="Authentication UI component implementation",
            acceptance_criteria=[
                AcceptanceCriteria(
                    criteria_id="CR001",
                    description="Code follows TypeScript best practices",
                    validation_method="static_analysis",
                    success_criteria="No TypeScript errors or warnings"
                )
            ]
        )

        # Find the spawned agent ID from messages
        spawned_agent_id = None
        for msg in all_messages:
            if msg['subject'] == 'mycelis-test.agents.lifecycle.ready':
                envelope = MessageEnvelope(**msg['data'])
                ready_msg = parse_message(envelope)
                if isinstance(ready_msg, AgentReadyMessage) and 'frontend_developer' in ready_msg.agent_id:
                    spawned_agent_id = ready_msg.agent_id
                    break

        assert spawned_agent_id is not None

        review_envelope = create_envelope(
            sender_id=spawned_agent_id,
            message_type="REVIEW_REQUEST",
            payload=review_request
        )

        await nats_connection.publish(
            "mycelis-test.quality.review.request",
            review_envelope.model_dump_json().encode('utf-8')
        )

        # Wait for QA review
        await asyncio.sleep(6)

        # Verify the complete workflow
        subjects_seen = [msg['subject'] for msg in all_messages]

        # Should have agent lifecycle messages
        assert any('mycelis-test.agents.lifecycle.ready' in subject for subject in subjects_seen)
        assert any('mycelis-test.agents.lifecycle.spawn' in subject for subject in subjects_seen)

        # Should have quality review messages
        assert any('mycelis-test.quality.review.request' in subject for subject in subjects_seen)
        assert any('mycelis-test.quality.review.response' in subject for subject in subjects_seen)

        # Cleanup
        await spawner.stop()
        await qa_agent.stop()

if __name__ == "__main__":
    # Run tests manually for debugging
    pytest.main([__file__, "-v", "-s"])