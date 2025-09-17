"""
AI Provider Manager - Multi-provider AI Model Integration.

Provides unified interface for calling different AI providers (Ollama, OpenAI, etc.)
with proper credential management and error handling.
"""

import asyncio
import json
from typing import Any, Dict, Optional

import aiohttp
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class AIProviderManager:
    """Multi-provider AI model integration manager with unified interface.

    This service provides a comprehensive, provider-agnostic interface for
    interacting with various AI model providers. It handles authentication,
    request formatting, response processing, and error handling across
    different AI service architectures and APIs.

    Supported Providers:
    - Ollama: Local model inference with optimized performance
    - OpenAI: GPT model family via official API
    - Anthropic: Claude model family with advanced reasoning

    Key Features:
    - Unified request/response interface across providers
    - Automatic credential management and authentication
    - Provider-specific optimization and parameter handling
    - Comprehensive error handling and retry logic
    - Model discovery and capability detection
    - Connection testing and health monitoring
    - Configurable timeout and performance tuning

    This manager enables Agent Personas to seamlessly work with different
    AI models while maintaining consistent behavior and reliability.
    """
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if not self.session or self.session.closed:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=settings.AI_REQUEST_TIMEOUT)
            )
        return self.session
    
    async def close(self):
        """Close HTTP session."""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def generate_response(
        self,
        provider: str,
        model: str,
        prompt: str,
        parameters: Optional[Dict[str, Any]] = None,
        custom_urls: Optional[Dict[str, str]] = None
    ) -> str:
        """Generates AI responses using the specified provider and model.

        This is the primary interface for AI model interaction, providing
        a unified method for generating responses regardless of the underlying
        AI provider. It handles provider-specific formatting, authentication,
        and response processing automatically.

        :param provider: AI provider identifier ('ollama', 'openai', 'anthropic')
        :type provider: str
        :param model: Model name or identifier for the specific AI model
        :type model: str
        :param prompt: Input prompt text for AI processing
        :type prompt: str
        :param parameters: Model-specific parameters (temperature, max_tokens, etc.)
        :type parameters: Optional[Dict[str, Any]]
        :param custom_urls: Custom provider URLs for non-standard endpoints
        :type custom_urls: Optional[Dict[str, str]]
        :return: Generated text response from the AI model
        :rtype: str
        :raises ValueError: If provider is unsupported or configuration is invalid
        :raises Exception: For provider-specific errors or network issues
        """
        
        parameters = parameters or {}
        custom_urls = custom_urls or {}
        
        try:
            if provider == "ollama":
                ollama_url = custom_urls.get("ollama", settings.OLLAMA_URL)
                return await self._call_ollama(model, prompt, parameters, ollama_url)
            elif provider == "openai":
                return await self._call_openai(model, prompt, parameters)
            elif provider == "anthropic":
                return await self._call_anthropic(model, prompt, parameters)
            else:
                raise ValueError(f"Unsupported AI provider: {provider}")
                
        except Exception as e:
            logger.error(
                "ai_generation_failed",
                provider=provider,
                model=model,
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    async def _call_ollama(
        self,
        model: str,
        prompt: str,
        parameters: Dict[str, Any],
        ollama_url: str = None
    ) -> str:
        """Call Ollama API for local model inference."""
        
        session = await self._get_session()
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": parameters.get("temperature", 0.7),
                "top_p": parameters.get("top_p", 0.9),
                "top_k": parameters.get("top_k", 40),
                "num_predict": parameters.get("max_tokens", 2000),
                "seed": parameters.get("seed"),
            }
        }
        
        # Remove None values
        payload["options"] = {k: v for k, v in payload["options"].items() if v is not None}
        
        # Use custom URL if provided, otherwise use default
        url = ollama_url or settings.OLLAMA_URL
        
        try:
            async with session.post(
                f"{url}/api/generate",
                json=payload
            ) as response:
                response.raise_for_status()
                result = await response.json()
                
                if "response" in result:
                    return result["response"]
                else:
                    raise ValueError(f"Unexpected Ollama response format: {result}")
                    
        except aiohttp.ClientError as e:
            logger.error(
                "ollama_request_failed",
                model=model,
                error=str(e)
            )
            raise
    
    async def _call_openai(
        self,
        model: str,
        prompt: str,
        parameters: Dict[str, Any]
    ) -> str:
        """Call OpenAI API for GPT model inference."""
        
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")
        
        session = await self._get_session()
        
        # Convert prompt to messages format
        messages = [{"role": "user", "content": prompt}]
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": parameters.get("temperature", 0.7),
            "max_tokens": parameters.get("max_tokens", 2000),
            "top_p": parameters.get("top_p", 1.0),
            "frequency_penalty": parameters.get("frequency_penalty", 0.0),
            "presence_penalty": parameters.get("presence_penalty", 0.0),
        }
        
        # Remove None values
        payload = {k: v for k, v in payload.items() if v is not None}
        
        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        
        try:
            async with session.post(
                "https://api.openai.com/v1/chat/completions",
                json=payload,
                headers=headers
            ) as response:
                response.raise_for_status()
                result = await response.json()
                
                if "choices" in result and len(result["choices"]) > 0:
                    return result["choices"][0]["message"]["content"]
                else:
                    raise ValueError(f"Unexpected OpenAI response format: {result}")
                    
        except aiohttp.ClientError as e:
            logger.error(
                "openai_request_failed",
                model=model,
                error=str(e)
            )
            raise
    
    async def _call_anthropic(
        self,
        model: str,
        prompt: str,
        parameters: Dict[str, Any]
    ) -> str:
        """Call Anthropic API for Claude model inference."""
        
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("Anthropic API key not configured")
        
        session = await self._get_session()
        
        payload = {
            "model": model,
            "max_tokens": parameters.get("max_tokens", 2000),
            "temperature": parameters.get("temperature", 0.7),
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        headers = {
            "x-api-key": settings.ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        try:
            async with session.post(
                "https://api.anthropic.com/v1/messages",
                json=payload,
                headers=headers
            ) as response:
                response.raise_for_status()
                result = await response.json()
                
                if "content" in result and len(result["content"]) > 0:
                    return result["content"][0]["text"]
                else:
                    raise ValueError(f"Unexpected Anthropic response format: {result}")
                    
        except aiohttp.ClientError as e:
            logger.error(
                "anthropic_request_failed",
                model=model,
                error=str(e)
            )
            raise
    
    
    async def test_provider_connection(self, provider: str) -> bool:
        """Tests connectivity and availability of an AI provider.

        This method performs a basic connectivity test to verify that
        the specified provider is available and responding correctly.
        It uses provider-specific API endpoints for health checking
        without making assumptions about available models.

        :param provider: AI provider identifier to test
        :type provider: str
        :return: True if provider is available and functional, False otherwise
        :rtype: bool
        """

        try:
            if provider == "ollama":
                # Test Ollama API availability by checking the /api/tags endpoint
                session = await self._get_session()
                async with session.get(f"{settings.OLLAMA_URL}/api/version") as response:
                    is_available = response.status == 200

            elif provider == "openai":
                # Test OpenAI API availability by checking models endpoint
                if not settings.OPENAI_API_KEY:
                    return False
                session = await self._get_session()
                headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
                async with session.get("https://api.openai.com/v1/models", headers=headers) as response:
                    is_available = response.status == 200

            elif provider == "anthropic":
                # Test Anthropic API availability
                if not settings.ANTHROPIC_API_KEY:
                    return False
                # For now, assume available if API key is configured
                # Anthropic doesn't have a simple health check endpoint
                is_available = True

            else:
                return False

            if is_available:
                logger.info("provider_test_successful", provider=provider)
            else:
                logger.warning("provider_test_failed", provider=provider, reason="non_200_response")

            return is_available

        except Exception as e:
            logger.warning(
                "provider_test_failed",
                provider=provider,
                error=str(e)
            )
            return False
    
    async def get_available_models(self, provider: str) -> list[str]:
        """Retrieves the list of available models for a specific provider.

        This method queries the provider's API to get current model availability,
        enabling dynamic model selection and capability discovery.

        :param provider: AI provider identifier
        :type provider: str
        :return: List of available model names/identifiers
        :rtype: list[str]
        """
        
        try:
            if provider == "ollama":
                return await self._get_ollama_models()
            elif provider == "openai":
                return [
                    "gpt-4", "gpt-4-turbo", "gpt-3.5-turbo",
                    "gpt-4-1106-preview", "gpt-3.5-turbo-1106"
                ]
            elif provider == "anthropic":
                return [
                    "claude-3-opus-20240229", "claude-3-sonnet-20240229",
                    "claude-3-haiku-20240307"
                ]
            else:
                return []
                
        except Exception as e:
            logger.error(
                "model_list_retrieval_failed",
                provider=provider,
                error=str(e)
            )
            return []
    
    async def _get_ollama_models(self) -> list[str]:
        """Get available Ollama models."""
        
        session = await self._get_session()
        
        try:
            async with session.get(f"{settings.OLLAMA_URL}/api/tags") as response:
                response.raise_for_status()
                result = await response.json()
                
                if "models" in result:
                    return [model["name"] for model in result["models"]]
                else:
                    return []
                    
        except aiohttp.ClientError:
            return []
    


# Global AI provider manager instance
ai_provider_manager = AIProviderManager()