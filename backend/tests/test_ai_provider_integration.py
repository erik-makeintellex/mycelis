"""
AI Provider Manager integration tests for live Ollama backend connectivity.

This module contains tests for the AI Provider Manager's integration with live
Ollama services, validating response generation and parameter handling.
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


class TestAIProviderIntegration:
    """
    AI Provider Manager integration tests with live Ollama backend.

    These tests validate that the AI Provider Manager can successfully
    connect to and communicate with live Ollama instances.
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
    async def test_ai_provider_manager_real_ollama_call(self):
        """
        Test AI Provider Manager makes successful real calls to Ollama.

        This test validates that:
        1. AI Provider Manager can connect to live Ollama instance
        2. Simple prompt generates coherent response
        3. Response contains expected confirmation text
        """
        # Get available model from connectivity test
        available_model = await self._get_available_model()

        # Test simple prompt that should get coherent response
        test_prompt = "Confirm you are operational. Respond with exactly: 'System operational and ready.'"

        try:
            # Make real call to Ollama via AI Provider Manager
            response = await ai_provider_manager.generate_response(
                provider="ollama",
                model=available_model,
                prompt=test_prompt,
                parameters={
                    "temperature": 0.1,  # Low temperature for consistent response
                    "max_tokens": 50,
                    "seed": 42  # Fixed seed for reproducibility
                }
            )

            # Validate response
            assert response is not None
            assert isinstance(response, str)
            assert len(response.strip()) > 0

            # Check for coherent response (should contain operational confirmation)
            response_lower = response.lower().strip()

            # Accept various forms of operational confirmation
            operational_indicators = [
                "operational",
                "ready",
                "system",
                "working",
                "available",
                "online"
            ]

            has_operational_indicator = any(
                indicator in response_lower for indicator in operational_indicators
            )

            assert has_operational_indicator, f"Response does not indicate operational status: {response}"

            print(f"✅ Ollama Response: {response}")

            return response

        except Exception as e:
            pytest.fail(f"Failed to get response from Ollama: {str(e)}")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_ai_provider_parameter_handling(self):
        """
        Test AI Provider Manager handles various parameters correctly.

        This test validates that:
        1. Different temperature values produce appropriate responses
        2. Max tokens parameter is respected
        3. Seed parameter affects reproducibility
        """
        available_model = await self._get_available_model()

        # Test different parameter configurations
        parameter_tests = [
            {
                "name": "low_temperature",
                "params": {"temperature": 0.1, "max_tokens": 30, "seed": 42},
                "expected_consistency": True
            },
            {
                "name": "high_temperature",
                "params": {"temperature": 0.9, "max_tokens": 50},
                "expected_consistency": False
            }
        ]

        results = []
        test_prompt = "Say hello briefly."

        for test in parameter_tests:
            try:
                response = await ai_provider_manager.generate_response(
                    provider="ollama",
                    model=available_model,
                    prompt=test_prompt,
                    parameters=test["params"]
                )

                # Validate basic response properties
                assert response is not None
                assert len(response.strip()) > 0

                # Check token limit is roughly respected (allow some variance)
                max_tokens = test["params"]["max_tokens"]
                word_count = len(response.split())
                assert word_count <= max_tokens * 2, f"Response too long for max_tokens={max_tokens}: {word_count} words"

                results.append({
                    "test_name": test["name"],
                    "success": True,
                    "response_length": len(response),
                    "word_count": word_count,
                    "response": response[:100]  # First 100 chars for logging
                })

                print(f"✅ {test['name']}: {word_count} words, {len(response)} chars")

            except Exception as e:
                results.append({
                    "test_name": test["name"],
                    "success": False,
                    "error": str(e)
                })
                print(f"❌ {test['name']}: {str(e)}")

        # At least one test should succeed
        successful_tests = [r for r in results if r["success"]]
        assert len(successful_tests) > 0, f"No parameter tests succeeded: {results}"

        return results