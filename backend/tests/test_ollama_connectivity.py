"""
Basic Ollama service connectivity tests for live AI backend integration.

This module contains tests for basic Ollama service connectivity and availability.
These tests validate that the Ollama service is running and has models available
for live AI backend integration.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional

import pytest
import aiohttp

from app.core.config import settings


class TestOllamaConnectivity:
    """
    Basic Ollama service connectivity and availability tests.

    These tests validate that the Ollama service is accessible and has
    models available for live AI backend integration testing.
    """

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_ollama_service_connectivity(self):
        """
        Test basic connectivity to local Ollama service.

        This test validates that:
        1. Ollama service is running on localhost:11434
        2. At least one model is available
        3. Service responds to health check requests
        """
        # Test Ollama service is accessible
        async with aiohttp.ClientSession() as session:
            try:
                # Check if Ollama is running
                async with session.get(f"{settings.OLLAMA_URL}/api/tags") as response:
                    assert response.status == 200
                    models_data = await response.json()

                    # Validate response structure
                    assert "models" in models_data
                    available_models = models_data["models"]
                    assert len(available_models) > 0, "No models available in Ollama. Please install at least one model."

                    # Log available models for debugging
                    model_names = [model["name"] for model in available_models]
                    print(f"Available Ollama models: {model_names}")

                    # Store first available model for use in subsequent tests
                    return model_names[0]

            except aiohttp.ClientConnectorError:
                pytest.skip("Ollama service not running on localhost:11434. Please start Ollama service.")
            except Exception as e:
                pytest.fail(f"Unexpected error connecting to Ollama: {str(e)}")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_error_handling_with_invalid_model(self):
        """
        Test error handling when invalid model is requested.

        This validates that:
        1. Invalid model requests are handled gracefully
        2. Appropriate errors are raised
        3. Error messages are informative
        """
        from app.services.ai_provider import ai_provider_manager

        invalid_model = "nonexistent_model_12345"

        # Skip this test if Ollama is not running (expect connection error, not model error)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{settings.OLLAMA_URL}/api/tags") as response:
                    pass  # If this succeeds, Ollama is running
        except aiohttp.ClientConnectorError:
            pytest.skip("Ollama service not running - skipping invalid model test")

        with pytest.raises(Exception) as exc_info:
            await ai_provider_manager.generate_response(
                provider="ollama",
                model=invalid_model,
                prompt="Test prompt",
                parameters={"temperature": 0.5}
            )

        # Validate error information
        error_message = str(exc_info.value)
        assert invalid_model in error_message or "not found" in error_message.lower()

        print(f"✅ Invalid model error handled correctly: {error_message}")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_ai_backend_configuration_integration(self):
        """
        Test that stored ai_backend_config works with live Ollama integration.

        This test validates that:
        1. Configuration settings are properly applied
        2. AI request timeout settings work correctly
        3. Model parameters from config are used
        4. Error handling works with live backend
        """
        from app.services.ai_provider import ai_provider_manager

        # Test configuration values are being used
        assert settings.OLLAMA_URL == "http://localhost:11434"
        assert settings.AI_MODE == "local"
        assert settings.AI_REQUEST_TIMEOUT > 0

        # Get available model
        available_model = await self.test_ollama_service_connectivity()

        # Test with various configuration parameters
        test_configs = [
            {
                "temperature": 0.1,
                "max_tokens": 50,
                "seed": 123,
                "description": "Low temperature, deterministic"
            },
            {
                "temperature": 0.7,
                "max_tokens": 100,
                "top_p": 0.9,
                "description": "Moderate temperature, creative"
            }
        ]

        results = []

        for config in test_configs:
            description = config.pop("description")

            try:
                response = await ai_provider_manager.generate_response(
                    provider="ollama",
                    model=available_model,
                    prompt="Briefly confirm operational status.",
                    parameters=config
                )

                # Validate response
                assert response is not None
                assert len(response.strip()) > 0

                results.append({
                    "config": description,
                    "response_length": len(response),
                    "success": True
                })

                print(f"✅ Config '{description}': {len(response)} chars")

            except Exception as e:
                results.append({
                    "config": description,
                    "error": str(e),
                    "success": False
                })
                print(f"❌ Config '{description}': {str(e)}")

        # At least one configuration should work
        successful_configs = [r for r in results if r["success"]]
        assert len(successful_configs) > 0, f"No configurations worked: {results}"

        print(f"✅ {len(successful_configs)}/{len(results)} configurations successful")

        return results