"""
Phase M.1 specific Agent Runtime integration tests.

This module contains Phase M.1 deliverable tests that validate the primary
live AI backend connectivity requirements for the Executive Briefing workflow.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional
import uuid

import pytest
import aiohttp

from app.core.config import settings
from app.services.ai_provider import ai_provider_manager
from app.services.agent_runtime import AgentRuntime
from app.models.agent import AgentPersona
from app.models.task import TaskContext


class TestPhaseM1Integration:
    """
    Phase M.1 specific Agent Runtime integration tests.

    These tests validate the primary Phase M.1 deliverable for live AI
    backend connectivity with the Executive Briefing workflow.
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
    async def test_phase_m1_agent_runtime_live_ollama_connection(self):
        """
        PHASE M.1 DELIVERABLE: Test Agent Runtime connects to live Ollama service.

        This is the PRIMARY test for Phase M.1 that validates:
        1. Agent Runtime can connect to live Ollama instance using stored ai_backend_config
        2. Makes a real call to local Ollama service (not mocked)
        3. Receives a coherent text response from the AI
        4. Validates end-to-end connectivity for Executive Briefing workflow

        CRITICAL: This test makes REAL network calls to Ollama running on localhost:11434
        and validates that the Agent Runtime service can successfully communicate with
        the live AI backend.
        """
        # First verify Ollama connectivity
        try:
            available_model = await self._get_available_model()
        except Exception as e:
            pytest.skip(f"Ollama service not available: {str(e)}")

        # Create a minimal test agent persona specifically for Phase M.1 validation
        phase_m1_persona = AgentPersona(
            persona_id=uuid.uuid4(),
            name="Phase M.1 Connectivity Agent",
            category="connectivity_test",
            system_prompt="""
            <instructions>
            You are an AI agent validating live backend connectivity for Phase M.1.
            Your task is to confirm operational status in a clear, professional manner.
            </instructions>

            <workflow>
            1. Acknowledge the connectivity test request
            2. Confirm you are operational and ready
            3. Provide a brief confirmation message
            </workflow>

            <examples>
            User: "Confirm you are operational."
            You: "I am operational and ready. Phase M.1 AI backend connection confirmed."
            </examples>
            """.strip(),
            allowed_tools=[],  # No tools needed for basic connectivity
            default_provider="ollama",  # Using stored ai_backend_config
            default_model=available_model,
            model_parameters={
                "temperature": 0.1,  # Low temperature for consistent responses
                "max_tokens": 50,
                "seed": 42  # Fixed seed for reproducibility
            },
            is_active=True
        )

        # Create test context with simple operational confirmation request
        test_context = {
            "task_metadata": {
                "user_request": "Confirm you are operational.",
                "task_type": "phase_m1_connectivity_validation",
                "phase": "M.1"
            },
            "execution_state": {
                "current_step": "connectivity_test",
                "completion_status": "pending"
            },
            "agent_messages": [],
            "tool_outputs": {},
            "intermediate_results": {}
        }

        # Create Agent Runtime instance
        agent_runtime = AgentRuntime()
        execution_id = str(uuid.uuid4())

        # Mock minimal execution tracking for the test
        agent_runtime.active_executions[execution_id] = type('MockExecution', (), {
            'prompt_sent': None,
            'ai_response': None,
            'ai_response_time_ms': None
        })()

        try:
            # Execute the agent's thought process with REAL Ollama connection
            print("🔄 Phase M.1: Testing live Agent Runtime → Ollama connection...")

            updated_context = await agent_runtime._execute_thought_process(
                execution_id=execution_id,
                persona=phase_m1_persona,
                context=test_context
            )

            # Validate the Agent Runtime successfully connected and received response
            assert updated_context is not None, "Agent Runtime returned no context"
            assert "agent_messages" in updated_context, "No agent_messages in response context"

            # Extract the AI response from the context
            agent_messages = updated_context["agent_messages"]
            assert len(agent_messages) > 0, "Agent Runtime produced no response messages"

            # Find the agent's response
            ai_response = None
            for message in agent_messages:
                if message.get("from") == phase_m1_persona.name:
                    ai_response = message.get("content", "")
                    break

            # Validate AI response exists and is coherent
            assert ai_response is not None, "Agent Runtime did not produce AI response"
            assert len(ai_response.strip()) > 0, "AI response is empty"

            # Validate response contains operational confirmation
            response_lower = ai_response.lower()
            operational_indicators = [
                "operational",
                "ready",
                "confirmed",
                "working",
                "available",
                "connection",
                "backend"
            ]

            has_operational_confirmation = any(
                indicator in response_lower for indicator in operational_indicators
            )

            assert has_operational_confirmation, (
                f"AI response does not confirm operational status: {ai_response}"
            )

            # Validate execution state was properly updated
            assert updated_context["execution_state"]["last_agent"] == phase_m1_persona.name
            assert "connectivity_test" in updated_context["execution_state"]["current_step"]

            # SUCCESS: Phase M.1 Agent Runtime → Live Ollama connection validated
            print(f"✅ Phase M.1 SUCCESS: Agent Runtime connected to live Ollama")
            print(f"   📡 Model Used: {available_model}")
            print(f"   🤖 AI Response: {ai_response}")
            print(f"   🔗 Connection: Agent Runtime → AI Provider Manager → Ollama")
            print(f"   ✅ Live AI Backend Integration: FUNCTIONAL")

            return {
                "phase": "M.1",
                "test_type": "live_agent_runtime_ollama_connection",
                "success": True,
                "model_used": available_model,
                "ai_response": ai_response,
                "response_length": len(ai_response),
                "has_operational_confirmation": has_operational_confirmation,
                "execution_context": updated_context
            }

        except Exception as e:
            pytest.fail(f"Phase M.1 Agent Runtime → Live Ollama connection failed: {str(e)}")
        finally:
            # Cleanup
            if execution_id in agent_runtime.active_executions:
                del agent_runtime.active_executions[execution_id]