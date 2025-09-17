"""
Executive Briefing workflow integration tests for live AI backend readiness.

This module contains tests validating that the live AI backend is ready for
Executive Briefing workflows, including researcher and summarizer personas.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional

import pytest
import aiohttp

from app.core.config import settings
from app.services.ai_provider import ai_provider_manager


@pytest.mark.integration
class TestExecutiveBriefingIntegration:
    """
    Executive Briefing workflow readiness tests for live AI backend.

    These tests validate that the live AI backend connectivity is ready
    for the Executive Briefing workflow demonstration.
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
    async def test_executive_briefing_workflow_ai_backend_readiness(self):
        """
        Test that AI backend is ready for Executive Briefing workflow.

        This test validates that:
        1. Ollama can handle executive briefing type prompts
        2. AI responses are suitable for business analysis workflows
        3. Response quality meets Executive Briefing requirements
        """
        # Get available model
        available_model = await self._get_available_model()

        # Create Executive Briefing style prompt
        executive_prompt = """
        EXECUTIVE BRIEFING TASK: Provide a brief analysis of the current status.

        Context: You are an AI assistant helping with executive briefing preparation.
        Your role is to provide clear, professional analysis suitable for business leaders.

        Request: Confirm your readiness to assist with executive briefing tasks.

        Instructions:
        1. Acknowledge your understanding of the executive briefing context
        2. Confirm your operational readiness
        3. Briefly describe your capabilities for business analysis

        Please respond in a professional, business-appropriate tone.
        """

        try:
            # Make real call with executive briefing context
            response = await ai_provider_manager.generate_response(
                provider="ollama",
                model=available_model,
                prompt=executive_prompt,
                parameters={
                    "temperature": 0.3,  # Moderate temperature for professional responses
                    "max_tokens": 200,
                    "top_p": 0.9
                }
            )

            # Validate response quality for executive briefing
            assert response is not None
            assert isinstance(response, str)
            assert len(response.strip()) > 0

            response_text = response.strip()

            # Check for professional tone indicators
            professional_indicators = [
                "executive",
                "briefing",
                "analysis",
                "business",
                "professional",
                "ready",
                "operational",
                "assist",
                "capabilities"
            ]

            response_lower = response_text.lower()
            professional_score = sum(
                1 for indicator in professional_indicators
                if indicator in response_lower
            )

            # Should have at least 3 professional indicators
            assert professional_score >= 3, (
                f"Response lacks professional business tone (score: {professional_score}/9): {response_text}"
            )

            # Check minimum response length for substantive content
            assert len(response_text) >= 50, "Response too brief for executive briefing context"

            # Check response structure (should be coherent sentences)
            sentences = [s.strip() for s in response_text.split('.') if s.strip()]
            assert len(sentences) >= 2, "Response lacks proper sentence structure"

            print(f"✅ Executive Briefing AI Response (Professional Score: {professional_score}/9):")
            print(f"   {response_text}")

            return response_text

        except Exception as e:
            pytest.fail(f"Executive Briefing AI backend test failed: {str(e)}")

    @pytest.mark.asyncio
    async def test_end_to_end_executive_briefing_ai_readiness(self):
        """
        End-to-end test validating Executive Briefing workflow AI readiness.

        This comprehensive test validates:
        1. Ollama connectivity for researcher persona
        2. Ollama connectivity for summarizer persona
        3. Quality of responses for business context
        4. Integration readiness for live workflow
        """
        # Test basic connectivity first
        available_model = await self._get_available_model()

        # Test researcher persona readiness
        researcher_prompt = """
        You are a Web Researcher for executive briefing preparation.
        Task: Confirm your readiness to research topics for executive briefings.
        Respond professionally and confirm your capabilities.
        """

        researcher_response = await ai_provider_manager.generate_response(
            provider="ollama",
            model=available_model,
            prompt=researcher_prompt,
            parameters={"temperature": 0.3, "max_tokens": 150}
        )

        assert len(researcher_response.strip()) > 0
        assert any(word in researcher_response.lower() for word in ["research", "ready", "capable"])

        # Test summarizer persona readiness
        summarizer_prompt = """
        You are an Executive Summarizer for business briefing preparation.
        Task: Confirm your readiness to create executive summaries.
        Respond professionally and describe your analysis capabilities.
        """

        summarizer_response = await ai_provider_manager.generate_response(
            provider="ollama",
            model=available_model,
            prompt=summarizer_prompt,
            parameters={"temperature": 0.3, "max_tokens": 150}
        )

        assert len(summarizer_response.strip()) > 0
        assert any(word in summarizer_response.lower() for word in ["summary", "analysis", "executive"])

        print("✅ Executive Briefing AI Backend Readiness:")
        print(f"   🔍 Researcher: {len(researcher_response)} chars")
        print(f"   📊 Summarizer: {len(summarizer_response)} chars")
        print("   ✅ Executive Briefing AI Backend Integration Ready")

        return {
            "researcher_response": researcher_response,
            "summarizer_response": summarizer_response,
            "model_used": available_model,
            "integration_ready": True
        }

