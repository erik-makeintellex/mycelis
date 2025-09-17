"""
AI Provider Manager business context tests for executive briefing readiness.

This module contains tests that validate the AI Provider Manager's readiness
for business and executive briefing contexts.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional

import pytest
import aiohttp

from app.core.config import settings
from app.services.ai_provider import ai_provider_manager


class TestAIProviderBusiness:
    """
    AI Provider Manager business context readiness tests.

    These tests validate that the AI Provider Manager can handle
    business and executive briefing contexts appropriately.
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
    async def test_ai_provider_business_context_readiness(self):
        """
        Test AI Provider Manager readiness for business analysis contexts.

        This test validates that:
        1. AI can handle professional business prompts
        2. Responses are appropriate for executive briefing contexts
        3. Response quality meets business communication standards
        """
        available_model = await self._get_available_model()

        # Business analysis prompt
        business_prompt = """
        BUSINESS ANALYSIS TASK: Provide a brief professional response.

        Context: You are an AI assistant supporting executive briefing preparation.
        Your role is to provide clear, professional analysis suitable for business leaders.

        Request: Confirm your readiness to assist with business analysis tasks.

        Instructions:
        1. Acknowledge your understanding of the business context
        2. Confirm your operational readiness
        3. Briefly describe your capabilities for business analysis

        Please respond in a professional, business-appropriate tone.
        """

        try:
            response = await ai_provider_manager.generate_response(
                provider="ollama",
                model=available_model,
                prompt=business_prompt,
                parameters={
                    "temperature": 0.3,  # Moderate temperature for professional responses
                    "max_tokens": 200,
                    "top_p": 0.9
                }
            )

            # Validate response quality for business context
            assert response is not None
            assert isinstance(response, str)
            assert len(response.strip()) > 0

            response_text = response.strip()

            # Check for professional tone indicators
            professional_indicators = [
                "business",
                "professional",
                "analysis",
                "executive",
                "briefing",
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
            assert len(response_text) >= 50, "Response too brief for business context"

            # Check response structure (should be coherent sentences)
            sentences = [s.strip() for s in response_text.split('.') if s.strip()]
            assert len(sentences) >= 2, "Response lacks proper sentence structure"

            print(f"✅ Business Analysis AI Response (Professional Score: {professional_score}/9):")
            print(f"   {response_text}")

            return {
                "response": response_text,
                "professional_score": professional_score,
                "length": len(response_text),
                "sentence_count": len(sentences)
            }

        except Exception as e:
            pytest.fail(f"Business context AI test failed: {str(e)}")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_ai_provider_executive_briefing_tone(self):
        """
        Test AI Provider Manager produces appropriate executive briefing tone.

        This test validates:
        1. Response tone is professional and concise
        2. Content is suitable for C-level executives
        3. Information is presented clearly and actionably
        """
        available_model = await self._get_available_model()

        executive_prompt = """
        EXECUTIVE BRIEFING: Summarize the current status of our AI capabilities.

        Context: You are preparing a brief for the CEO about our AI platform readiness.
        The CEO needs to understand our current capabilities in simple, direct terms.

        Task: Provide a 2-3 sentence executive summary of AI system operational status.

        Focus on:
        - Current operational state
        - Key capabilities available
        - Readiness for business deployment
        """

        try:
            response = await ai_provider_manager.generate_response(
                provider="ollama",
                model=available_model,
                prompt=executive_prompt,
                parameters={
                    "temperature": 0.2,  # Low temperature for consistent executive tone
                    "max_tokens": 100,
                    "top_p": 0.8
                }
            )

            # Validate executive-appropriate response
            assert response is not None
            assert len(response.strip()) > 0

            response_text = response.strip()

            # Check for executive communication indicators
            executive_indicators = [
                "operational",
                "ready",
                "capabilities",
                "system",
                "deployment",
                "business",
                "status"
            ]

            response_lower = response_text.lower()
            executive_score = sum(
                1 for indicator in executive_indicators
                if indicator in response_lower
            )

            # Should have appropriate executive language
            assert executive_score >= 2, (
                f"Response lacks executive communication style: {response_text}"
            )

            # Should be concise but substantive
            assert 20 <= len(response_text) <= 500, (
                f"Response length inappropriate for executive briefing: {len(response_text)} chars"
            )

            print(f"✅ Executive Briefing Response (Score: {executive_score}/7):")
            print(f"   {response_text}")

            return {
                "response": response_text,
                "executive_score": executive_score,
                "length": len(response_text),
                "tone_appropriate": True
            }

        except Exception as e:
            pytest.fail(f"Executive briefing tone test failed: {str(e)}")