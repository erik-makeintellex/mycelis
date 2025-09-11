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
    """
    Manages connections and requests to various AI providers.
    
    Supports multiple providers with unified interface:
    - Ollama (local models)
    - OpenAI (GPT models)
    - Anthropic (Claude models)
    - LocalAI (local OpenAI-compatible API)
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
        """
        Generate AI response using specified provider and model.
        
        Args:
            provider: AI provider (ollama, openai, anthropic, localai)
            model: Model name
            prompt: Input prompt
            parameters: Model parameters (temperature, max_tokens, etc.)
            custom_urls: Custom URLs for providers (e.g., {'ollama': 'http://custom:11434'})
            
        Returns:
            Generated text response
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
            elif provider == "localai":
                return await self._call_localai(model, prompt, parameters)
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
    
    async def _call_localai(
        self,
        model: str,
        prompt: str,
        parameters: Dict[str, Any]
    ) -> str:
        """Call LocalAI API (OpenAI-compatible local API)."""
        
        session = await self._get_session()
        
        # Use OpenAI-compatible format
        messages = [{"role": "user", "content": prompt}]
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": parameters.get("temperature", 0.7),
            "max_tokens": parameters.get("max_tokens", 2000),
            "top_p": parameters.get("top_p", 1.0),
        }
        
        # Remove None values
        payload = {k: v for k, v in payload.items() if v is not None}
        
        try:
            async with session.post(
                f"{settings.LOCAL_AI_URL}/v1/chat/completions",
                json=payload
            ) as response:
                response.raise_for_status()
                result = await response.json()
                
                if "choices" in result and len(result["choices"]) > 0:
                    return result["choices"][0]["message"]["content"]
                else:
                    raise ValueError(f"Unexpected LocalAI response format: {result}")
                    
        except aiohttp.ClientError as e:
            logger.error(
                "localai_request_failed",
                model=model,
                error=str(e)
            )
            raise
    
    async def test_provider_connection(self, provider: str) -> bool:
        """Test connection to AI provider."""
        
        try:
            test_prompt = "Hello, please respond with 'OK' to confirm you are working."
            
            # Use a simple test model for each provider
            if provider == "ollama":
                response = await self._call_ollama("llama2", test_prompt, {})
            elif provider == "openai":
                response = await self._call_openai("gpt-3.5-turbo", test_prompt, {})
            elif provider == "anthropic":
                response = await self._call_anthropic("claude-3-haiku-20240307", test_prompt, {})
            elif provider == "localai":
                response = await self._call_localai("gpt-3.5-turbo", test_prompt, {})
            else:
                return False
            
            logger.info(
                "provider_test_successful",
                provider=provider,
                response_preview=response[:100]
            )
            return True
            
        except Exception as e:
            logger.warning(
                "provider_test_failed",
                provider=provider,
                error=str(e)
            )
            return False
    
    async def get_available_models(self, provider: str) -> list[str]:
        """Get list of available models for a provider."""
        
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
            elif provider == "localai":
                return await self._get_localai_models()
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
    
    async def _get_localai_models(self) -> list[str]:
        """Get available LocalAI models."""
        
        session = await self._get_session()
        
        try:
            async with session.get(f"{settings.LOCAL_AI_URL}/v1/models") as response:
                response.raise_for_status()
                result = await response.json()
                
                if "data" in result:
                    return [model["id"] for model in result["data"]]
                else:
                    return []
                    
        except aiohttp.ClientError:
            return []


# Global AI provider manager instance
ai_provider_manager = AIProviderManager()