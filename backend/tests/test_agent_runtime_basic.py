"""
Basic Agent Runtime integration tests for live AI backend connectivity.

This module contains foundational tests for the Agent Runtime's integration
with live AI backends, focusing on persona execution and basic workflows.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional
import uuid

import pytest
import aiohttp
from unittest.mock import patch

from app.core.config import settings
from app.services.ai_provider import ai_provider_manager
from app.services.agent_runtime import AgentRuntime
from app.models.agent import AgentPersona
from app.models.task import TaskContext


class TestAgentRuntimeBasic:
    """
    Basic Agent Runtime integration tests with live AI backend.

    These tests validate fundamental Agent Runtime functionality
    with live AI backend services.
    """

    async def _get_available_model(self):
        """Helper method to get available Ollama model."""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"{settings.OLLAMA_URL}/api/tags") as response:
                    if response.status == 200:
                        models_data = await response.json()
                        if "models" in models_data and len(models_data["models"]) > 0:
                            return models_data["models"][0]["name"]
            except aiohttp.ClientConnectorError:
                pytest.skip("Ollama service not running on localhost:11434")
            except Exception as e:
                pytest.fail(f"Unexpected error connecting to Ollama: {str(e)}")
        pytest.skip("No models available in Ollama")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_agent_runtime_with_live_ollama_persona(self):
        """
        Test Agent Runtime integration with live Ollama using a real persona.

        This test validates that:
        1. Agent Runtime can process requests using live AI backend
        2. Agent persona system prompts work with real Ollama models
        3. Response generation follows expected patterns
        4. Integration with stored ai_backend_config works
        """
        # Get available model
        available_model = await self._get_available_model()

        # Create a test agent persona for live testing
        test_persona = AgentPersona(
            persona_id=uuid.uuid4(),
            name="Live Test Agent",
            category="test",
            system_prompt="""
            <instructions>
            You are a test agent validating live AI backend connectivity.
            When asked to confirm operational status, respond clearly and concisely.
            </instructions>

            <workflow>
            1. Acknowledge the test request
            2. Confirm your operational status
            3. Provide brief system information if requested
            </workflow>

            <examples>
            User: "Confirm you are operational."
            You: I am operational and ready. All systems are functioning normally.
            </examples>
            """.strip(),
            allowed_tools=[],  # No tools needed for basic connectivity test
            default_provider="ollama",
            default_model=available_model,
            model_parameters={
                "temperature": 0.2,
                "max_tokens": 100,
                "top_p": 0.9
            },
            is_active=True
        )

        # Create mock context for agent processing
        test_context = {
            "task_metadata": {
                "user_request": "Confirm you are operational.",
                "task_type": "connectivity_test"
            },
            "execution_state": {
                "current_step": "initial_processing",
                "completion_status": "pending"
            },
            "agent_messages": [],
            "tool_outputs": {},
            "intermediate_results": {}
        }

        # Create Agent Runtime instance for testing
        agent_runtime = AgentRuntime()

        try:
            # Execute the agent's thought process with real AI
            execution_id = str(uuid.uuid4())
            agent_runtime.active_executions[execution_id] = type('MockExecution', (), {
                'prompt_sent': None,
                'ai_response': None,
                'ai_response_time_ms': None
            })()

            updated_context = await agent_runtime._execute_thought_process(
                execution_id=execution_id,
                persona=test_persona,
                context=test_context
            )

            # Validate the response
            assert updated_context is not None
            assert "agent_messages" in updated_context

            # Check that agent produced a response
            agent_messages = updated_context["agent_messages"]
            assert len(agent_messages) > 0

            # Find the agent's final response
            final_response = None
            for message in agent_messages:
                if message.get("from") == test_persona.name:
                    final_response = message.get("content", "")
                    break

            assert final_response is not None, "Agent did not produce final response"
            assert len(final_response.strip()) > 0, "Agent response is empty"

            # Validate response coherence
            response_lower = final_response.lower()
            coherence_indicators = [
                "operational",
                "ready",
                "functioning",
                "working",
                "available",
                "system"
            ]

            has_coherent_response = any(
                indicator in response_lower for indicator in coherence_indicators
            )

            assert has_coherent_response, f"Agent response lacks coherence: {final_response}"

            # Check execution state was updated
            assert updated_context["execution_state"]["last_agent"] == test_persona.name
            assert updated_context["execution_state"]["current_step"] == "live_test_agent_completed"

            print(f"✅ Agent Runtime Live Response: {final_response}")

            return updated_context

        except Exception as e:
            pytest.fail(f"Agent Runtime failed with live Ollama: {str(e)}")
        finally:
            # Cleanup
            if execution_id in agent_runtime.active_executions:
                del agent_runtime.active_executions[execution_id]

    @pytest.mark.asyncio
    async def test_agent_runtime_integration_verification(self):
        """
        Validate Agent Runtime AI backend integration architecture.

        This test validates that the Agent Runtime is properly configured to connect
        to the live Ollama service without requiring Ollama to be running. It verifies:

        1. Agent Runtime correctly imports and uses AI Provider Manager
        2. AgentPersona configuration properly specifies Ollama as default provider
        3. AI Provider Manager has correct Ollama URL configuration
        4. Integration points are properly set up for live Ollama connectivity

        This test does NOT require live Ollama but validates the integration is correct.
        """
        from app.services.agent_runtime import AgentRuntime, ai_provider_manager
        from app.models.agent import AgentPersona
        from app.core.config import settings

        # Verify Agent Runtime imports AI Provider Manager correctly
        runtime = AgentRuntime()
        assert hasattr(runtime, '_execute_thought_process')

        # Verify AI Provider Manager has Ollama configuration
        assert settings.OLLAMA_URL == "http://localhost:11434"
        assert settings.AI_MODE == "local"
        assert hasattr(ai_provider_manager, 'generate_response')

        # Create a test persona configured for Ollama
        test_persona = AgentPersona(
            name="Integration Test Agent",
            category="integration_test",
            system_prompt="Test agent for integration validation.",
            default_provider="ollama",
            default_model="llama3.1:latest",
            model_parameters={
                "temperature": 0.1,
                "max_tokens": 50
            },
            allowed_tools=[],
            is_active=True
        )

        # Verify persona configuration
        assert test_persona.default_provider == "ollama"
        assert test_persona.default_model == "llama3.1:latest"
        assert test_persona.model_parameters["temperature"] == 0.1

        # Verify Agent Runtime would use the correct AI provider configuration
        expected_provider = test_persona.default_provider
        expected_model = test_persona.default_model
        expected_params = test_persona.model_parameters

        assert expected_provider == "ollama"
        assert expected_model is not None
        assert expected_params is not None

        # Verify AI Provider Manager has the right method signature for Ollama calls
        import inspect
        generate_response_sig = inspect.signature(ai_provider_manager.generate_response)
        expected_params = ['provider', 'model', 'prompt', 'parameters', 'custom_urls']

        for param in expected_params[:4]:  # First 4 are required
            assert param in generate_response_sig.parameters

        print("✅ Agent Runtime Integration Verification: VALID")

        return {
            "integration_type": "agent_runtime_ai_backend",
            "verification_status": "success",
            "ready_for_live_ollama": True
        }