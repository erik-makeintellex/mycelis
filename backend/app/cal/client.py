"""
CAL Client for MYCELIS Platform.

The main client interface for the Cognitive Abstraction Layer.
Provides a unified API for AI interactions across different providers
and handles provider selection, load balancing, and failover.
"""

import asyncio
import time
from typing import Dict, List, Optional, AsyncIterator

from app.core.config import settings
from app.core.logging import get_logger

from .models import (
    AIModel, AIRequest, AIResponse, AIStreamChunk, ModelProvider,
    ProviderHealth, ModelHealth
)
from .providers import BaseAIProvider, OllamaProvider, OpenAIProvider, LocalAIProvider

logger = get_logger(__name__)


class CALClient:
    """
    Main client for the Cognitive Abstraction Layer.
    
    Manages multiple AI providers and provides a unified interface
    for AI interactions. Handles provider initialization, health monitoring,
    and intelligent request routing.
    """
    
    def __init__(self):
        self.providers: Dict[ModelProvider, BaseAIProvider] = {}
        self.models: Dict[str, AIModel] = {}
        self.is_initialized = False
        
    async def initialize(self) -> bool:
        """
        Initialize the CAL client and all providers.
        
        Returns:
            bool: True if at least one provider is available
        """
        logger.info("cal_client_initializing")
        
        try:
            # Initialize providers based on configuration
            if settings.AI_MODE in ["local", "hybrid"]:
                await self._initialize_local_providers()
                
            if settings.AI_MODE in ["cloud", "hybrid"] and not settings.AIR_GAPPED:
                await self._initialize_cloud_providers()
                
            # Discover available models
            await self._discover_models()
            
            self.is_initialized = True
            available_providers = sum(1 for p in self.providers.values() if p.is_available)
            
            logger.info(
                "cal_client_initialized",
                available_providers=available_providers,
                total_models=len(self.models)
            )
            
            return available_providers > 0
            
        except Exception as e:
            logger.error("cal_client_initialization_failed", error=str(e))
            return False
            
    async def _initialize_local_providers(self):
        """Initialize local AI providers."""
        logger.debug("initializing_local_providers")
        
        # Initialize Ollama
        ollama = OllamaProvider()
        if await ollama.initialize():
            self.providers[ModelProvider.OLLAMA] = ollama
            logger.info("ollama_provider_added")
            
        # Initialize LocalAI
        localai = LocalAIProvider() 
        if await localai.initialize():
            self.providers[ModelProvider.LOCAL_AI] = localai
            logger.info("localai_provider_added")
            
    async def _initialize_cloud_providers(self):
        """Initialize cloud AI providers."""
        logger.debug("initializing_cloud_providers")
        
        # Initialize OpenAI
        if settings.OPENAI_API_KEY:
            openai = OpenAIProvider()
            if await openai.initialize():
                self.providers[ModelProvider.OPENAI] = openai
                logger.info("openai_provider_added")
                
    async def _discover_models(self):
        """Discover available models from all providers."""
        logger.debug("discovering_models")
        
        self.models.clear()
        
        for provider_type, provider in self.providers.items():
            try:
                models = await provider.get_available_models()
                for model in models:
                    self.models[model.id] = model
                    
                logger.debug(
                    "models_discovered",
                    provider=provider_type.value,
                    model_count=len(models)
                )
                
            except Exception as e:
                logger.warning(
                    "model_discovery_failed",
                    provider=provider_type.value,
                    error=str(e)
                )
                
    async def get_available_models(self) -> List[AIModel]:
        """
        Get all available AI models.
        
        Returns:
            List[AIModel]: List of available models across all providers
        """
        if not self.is_initialized:
            await self.initialize()
            
        return list(self.models.values())
        
    async def get_model(self, model_id: str) -> Optional[AIModel]:
        """
        Get a specific model by ID.
        
        Args:
            model_id: The model identifier
            
        Returns:
            AIModel or None if not found
        """
        return self.models.get(model_id)
        
    async def generate(
        self,
        model_id: str,
        prompt: Optional[str] = None,
        messages: Optional[List] = None,
        **kwargs
    ) -> AIResponse:
        """
        Generate text using the specified model.
        
        Args:
            model_id: ID of the model to use
            prompt: Text prompt for completion
            messages: Chat messages for conversation
            **kwargs: Additional configuration parameters
            
        Returns:
            AIResponse: The generated response
            
        Raises:
            ValueError: If model not found
            RuntimeError: If no suitable provider available
        """
        logger.debug("cal_generation_requested", model_id=model_id)
        
        # Get model information
        model = await self.get_model(model_id)
        if not model:
            raise ValueError(f"Model {model_id} not found")
            
        # Get appropriate provider
        provider = self.providers.get(model.provider)
        if not provider or not provider.is_available:
            raise RuntimeError(f"Provider {model.provider} not available for model {model_id}")
            
        # Create request
        request = AIRequest(
            model_id=model_id,
            prompt=prompt,
            messages=messages,
            **kwargs
        )
        
        try:
            # Generate response
            start_time = time.time()
            response = await provider.generate(request)
            
            logger.info(
                "cal_generation_completed",
                model_id=model_id,
                provider=model.provider.value,
                duration_ms=(time.time() - start_time) * 1000,
                tokens=response.usage.get("total_tokens", 0)
            )
            
            return response
            
        except Exception as e:
            logger.error(
                "cal_generation_failed",
                model_id=model_id,
                provider=model.provider.value,
                error=str(e),
                error_type=type(e).__name__
            )
            raise
            
    async def stream_generate(
        self,
        model_id: str,
        prompt: Optional[str] = None,
        messages: Optional[List] = None,
        **kwargs
    ) -> AsyncIterator[AIStreamChunk]:
        """
        Generate text with streaming response.
        
        Args:
            model_id: ID of the model to use
            prompt: Text prompt for completion
            messages: Chat messages for conversation
            **kwargs: Additional configuration parameters
            
        Yields:
            AIStreamChunk: Streaming response chunks
            
        Raises:
            ValueError: If model not found
            RuntimeError: If no suitable provider available
        """
        logger.debug("cal_stream_generation_requested", model_id=model_id)
        
        # Get model information
        model = await self.get_model(model_id)
        if not model:
            raise ValueError(f"Model {model_id} not found")
            
        # Get appropriate provider
        provider = self.providers.get(model.provider)
        if not provider or not provider.is_available:
            raise RuntimeError(f"Provider {model.provider} not available for model {model_id}")
            
        # Create request
        request = AIRequest(
            model_id=model_id,
            prompt=prompt,
            messages=messages,
            **kwargs
        )
        
        try:
            start_time = time.time()
            chunk_count = 0
            
            async for chunk in provider.stream_generate(request):
                chunk_count += 1
                yield chunk
                
            logger.info(
                "cal_stream_generation_completed",
                model_id=model_id,
                provider=model.provider.value,
                duration_ms=(time.time() - start_time) * 1000,
                chunk_count=chunk_count
            )
            
        except Exception as e:
            logger.error(
                "cal_stream_generation_failed",
                model_id=model_id,
                provider=model.provider.value,
                error=str(e),
                error_type=type(e).__name__
            )
            raise
            
    async def health_check(self) -> Dict[ModelProvider, ProviderHealth]:
        """
        Check the health of all providers.
        
        Returns:
            Dict mapping provider types to their health status
        """
        logger.debug("cal_health_check_requested")
        
        health_results = {}
        
        for provider_type, provider in self.providers.items():
            try:
                health = await provider.health_check()
                health_results[provider_type] = health
                
            except Exception as e:
                logger.warning(
                    "provider_health_check_failed",
                    provider=provider_type.value,
                    error=str(e)
                )
                health_results[provider_type] = ProviderHealth(
                    provider=provider_type,
                    is_healthy=False,
                    is_available=False,
                    models=[],
                    connection_status="error",
                    last_check=time.time(),
                    error_message=str(e)
                )
                
        return health_results
        
    async def refresh_models(self):
        """Refresh the list of available models from all providers."""
        logger.info("cal_models_refresh_requested")
        await self._discover_models()
        
    def get_preferred_model(self, capability: str = None) -> Optional[str]:
        """
        Get the preferred model for a given capability.
        
        Args:
            capability: The required capability (optional)
            
        Returns:
            str: Model ID of the preferred model, or None if none available
        """
        # Simple preference logic - prioritize local models in local/hybrid mode
        if settings.AI_MODE in ["local", "hybrid"]:
            for model_id, model in self.models.items():
                if model.is_local and model.is_available:
                    if not capability or capability in [cap.value for cap in model.capabilities]:
                        return model_id
                        
        # Fallback to any available model
        for model_id, model in self.models.items():
            if model.is_available:
                if not capability or capability in [cap.value for cap in model.capabilities]:
                    return model_id
                    
        return None
        
    async def shutdown(self):
        """Shutdown the CAL client and clean up resources."""
        logger.info("cal_client_shutting_down")
        
        for provider in self.providers.values():
            if hasattr(provider, 'session') and provider.session:
                await provider.session.close()
                
        self.providers.clear()
        self.models.clear()
        self.is_initialized = False
        
        logger.info("cal_client_shutdown_completed")


# Global CAL client instance
cal_client = CALClient()