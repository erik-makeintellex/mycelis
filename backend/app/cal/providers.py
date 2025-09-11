"""
CAL AI Providers for MYCELIS Platform.

Implements concrete AI provider interfaces for different AI services.
Each provider handles the specifics of communicating with its respective
AI service while exposing a unified interface through the CAL.
"""

import asyncio
import time
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, AsyncIterator, Any

import aiohttp
from app.core.config import settings
from app.core.logging import get_logger

from .models import (
    AIModel, AIRequest, AIResponse, AIStreamChunk, ModelProvider,
    ModelHealth, ProviderHealth, ChatMessage, OLLAMA_MODELS, OPENAI_MODELS
)

logger = get_logger(__name__)


class BaseAIProvider(ABC):
    """Base class for all AI providers."""
    
    def __init__(self, provider_type: ModelProvider):
        self.provider_type = provider_type
        self.is_available = False
        self.last_health_check = 0.0
        self.error_message: Optional[str] = None
        
    @abstractmethod
    async def initialize(self) -> bool:
        """Initialize the provider and check availability."""
        pass
        
    @abstractmethod
    async def get_available_models(self) -> List[AIModel]:
        """Get list of available models from this provider."""
        pass
        
    @abstractmethod
    async def generate(self, request: AIRequest) -> AIResponse:
        """Generate text using the specified model."""
        pass
        
    @abstractmethod  
    async def stream_generate(self, request: AIRequest) -> AsyncIterator[AIStreamChunk]:
        """Generate text with streaming response."""
        pass
        
    @abstractmethod
    async def health_check(self) -> ProviderHealth:
        """Check the health of this provider."""
        pass
        

class OllamaProvider(BaseAIProvider):
    """Ollama local AI provider implementation."""
    
    def __init__(self):
        super().__init__(ModelProvider.OLLAMA)
        self.base_url = settings.OLLAMA_URL
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def initialize(self) -> bool:
        """Initialize Ollama provider."""
        logger.info("ollama_provider_initializing", base_url=self.base_url)
        
        try:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=settings.AI_REQUEST_TIMEOUT)
            )
            
            # Test connectivity
            async with self.session.get(f"{self.base_url}/api/version") as response:
                if response.status == 200:
                    self.is_available = True
                    logger.info("ollama_provider_initialized", base_url=self.base_url)
                    return True
                else:
                    self.error_message = f"Ollama server returned status {response.status}"
                    return False
                    
        except Exception as e:
            self.error_message = f"Failed to connect to Ollama: {str(e)}"
            logger.warning(
                "ollama_provider_initialization_failed",
                error=str(e),
                base_url=self.base_url
            )
            return False
            
    async def get_available_models(self) -> List[AIModel]:
        """Get available models from Ollama."""
        if not self.session or not self.is_available:
            return []
            
        try:
            async with self.session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    models = []
                    
                    for model_info in data.get("models", []):
                        model_name = model_info.get("name", "").split(":")[0]
                        if model_name in OLLAMA_MODELS:
                            model = OLLAMA_MODELS[model_name].copy()
                            model.is_available = True
                            models.append(model)
                    
                    return models
                else:
                    logger.warning("ollama_models_fetch_failed", status=response.status)
                    return []
                    
        except Exception as e:
            logger.error("ollama_models_fetch_error", error=str(e))
            return []
            
    async def generate(self, request: AIRequest) -> AIResponse:
        """Generate text using Ollama."""
        if not self.session or not self.is_available:
            raise RuntimeError("Ollama provider not available")
            
        logger.debug("ollama_generation_started", model=request.model_id)
        
        try:
            # Prepare Ollama request
            ollama_request = {
                "model": request.model_id,
                "prompt": request.prompt or "",
                "stream": False,
                "options": {}
            }
            
            # Apply configuration
            if request.config:
                if request.config.temperature is not None:
                    ollama_request["options"]["temperature"] = request.config.temperature
                if request.config.max_tokens is not None:
                    ollama_request["options"]["num_predict"] = request.config.max_tokens
                if request.config.top_p is not None:
                    ollama_request["options"]["top_p"] = request.config.top_p
                if request.config.top_k is not None:
                    ollama_request["options"]["top_k"] = request.config.top_k
                    
            # Handle chat messages
            if request.messages:
                ollama_request.pop("prompt", None)
                ollama_request["messages"] = [
                    {"role": msg.role, "content": msg.content}
                    for msg in request.messages
                ]
                
            start_time = time.time()
            
            async with self.session.post(
                f"{self.base_url}/api/generate" if request.prompt else f"{self.base_url}/api/chat",
                json=ollama_request
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    return AIResponse(
                        request_id=request.request_id,
                        model_id=request.model_id,
                        content=data.get("response", ""),
                        finish_reason="stop",
                        usage={
                            "prompt_tokens": data.get("prompt_eval_count", 0),
                            "completion_tokens": data.get("eval_count", 0),
                            "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
                        },
                        metadata={
                            "provider": "ollama",
                            "model_info": data.get("model", {}),
                            "duration_ms": (time.time() - start_time) * 1000
                        },
                        created_at=time.time()
                    )
                else:
                    error_text = await response.text()
                    raise RuntimeError(f"Ollama API error: {response.status} - {error_text}")
                    
        except Exception as e:
            logger.error(
                "ollama_generation_failed",
                model=request.model_id,
                error=str(e),
                error_type=type(e).__name__
            )
            raise
            
    async def stream_generate(self, request: AIRequest) -> AsyncIterator[AIStreamChunk]:
        """Stream generate text using Ollama."""
        if not self.session or not self.is_available:
            raise RuntimeError("Ollama provider not available")
            
        # TODO: Implement streaming generation
        # For now, fall back to regular generation and yield single chunk
        response = await self.generate(request)
        yield AIStreamChunk(
            request_id=response.request_id,
            model_id=response.model_id,
            content_delta=response.content,
            is_final=True,
            metadata=response.metadata
        )
        
    async def health_check(self) -> ProviderHealth:
        """Check Ollama provider health."""
        current_time = time.time()
        self.last_health_check = current_time
        
        try:
            if not self.session:
                await self.initialize()
                
            if self.session:
                async with self.session.get(
                    f"{self.base_url}/api/version",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        self.is_available = True
                        self.error_message = None
                        
                        # Check individual models
                        models = await self.get_available_models()
                        model_healths = [
                            ModelHealth(
                                model_id=model.id,
                                is_healthy=model.is_available,
                                is_available=model.is_available,
                                last_check=current_time
                            )
                            for model in models
                        ]
                        
                        return ProviderHealth(
                            provider=self.provider_type,
                            is_healthy=True,
                            is_available=True,
                            models=model_healths,
                            connection_status="connected",
                            last_check=current_time
                        )
                    else:
                        self.is_available = False
                        self.error_message = f"HTTP {response.status}"
                        
        except Exception as e:
            self.is_available = False
            self.error_message = str(e)
            logger.warning("ollama_health_check_failed", error=str(e))
            
        return ProviderHealth(
            provider=self.provider_type,
            is_healthy=False,
            is_available=self.is_available,
            models=[],
            connection_status="disconnected",
            last_check=current_time,
            error_message=self.error_message
        )
        

class OpenAIProvider(BaseAIProvider):
    """OpenAI cloud provider implementation."""
    
    def __init__(self):
        super().__init__(ModelProvider.OPENAI)
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = "https://api.openai.com/v1"
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def initialize(self) -> bool:
        """Initialize OpenAI provider."""
        logger.info("openai_provider_initializing")
        
        if not self.api_key:
            self.error_message = "OpenAI API key not configured"
            logger.warning("openai_provider_no_api_key")
            return False
            
        if settings.AIR_GAPPED:
            self.error_message = "OpenAI disabled in air-gapped mode"
            logger.info("openai_provider_disabled_air_gapped")
            return False
            
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            self.session = aiohttp.ClientSession(
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=settings.AI_REQUEST_TIMEOUT)
            )
            
            # Test API connectivity
            async with self.session.get(f"{self.base_url}/models") as response:
                if response.status == 200:
                    self.is_available = True
                    logger.info("openai_provider_initialized")
                    return True
                else:
                    self.error_message = f"OpenAI API returned status {response.status}"
                    return False
                    
        except Exception as e:
            self.error_message = f"Failed to connect to OpenAI: {str(e)}"
            logger.warning("openai_provider_initialization_failed", error=str(e))
            return False
            
    async def get_available_models(self) -> List[AIModel]:
        """Get available models from OpenAI."""
        if not self.session or not self.is_available:
            return []
            
        try:
            # For now, return pre-configured models
            # In production, we could query the API for available models
            return list(OPENAI_MODELS.values())
            
        except Exception as e:
            logger.error("openai_models_fetch_error", error=str(e))
            return []
            
    async def generate(self, request: AIRequest) -> AIResponse:
        """Generate text using OpenAI."""
        # TODO: Implement OpenAI API integration
        # For now, return a stub response
        raise NotImplementedError("OpenAI provider implementation pending")
        
    async def stream_generate(self, request: AIRequest) -> AsyncIterator[AIStreamChunk]:
        """Stream generate text using OpenAI."""
        # TODO: Implement OpenAI streaming
        raise NotImplementedError("OpenAI streaming implementation pending")
        
    async def health_check(self) -> ProviderHealth:
        """Check OpenAI provider health."""
        current_time = time.time()
        self.last_health_check = current_time
        
        return ProviderHealth(
            provider=self.provider_type,
            is_healthy=False,
            is_available=False,
            models=[],
            connection_status="not_implemented",
            last_check=current_time,
            error_message="OpenAI provider implementation pending"
        )
        

class LocalAIProvider(BaseAIProvider):
    """LocalAI provider implementation."""
    
    def __init__(self):
        super().__init__(ModelProvider.LOCAL_AI)
        self.base_url = settings.LOCAL_AI_URL
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def initialize(self) -> bool:
        """Initialize LocalAI provider."""
        logger.info("localai_provider_initializing", base_url=self.base_url)
        
        try:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=settings.AI_REQUEST_TIMEOUT)
            )
            
            # Test connectivity
            async with self.session.get(f"{self.base_url}/v1/models") as response:
                if response.status == 200:
                    self.is_available = True
                    logger.info("localai_provider_initialized")
                    return True
                else:
                    self.error_message = f"LocalAI server returned status {response.status}"
                    return False
                    
        except Exception as e:
            self.error_message = f"Failed to connect to LocalAI: {str(e)}"
            logger.warning("localai_provider_initialization_failed", error=str(e))
            return False
            
    async def get_available_models(self) -> List[AIModel]:
        """Get available models from LocalAI."""
        # TODO: Implement LocalAI model discovery
        return []
        
    async def generate(self, request: AIRequest) -> AIResponse:
        """Generate text using LocalAI."""
        # TODO: Implement LocalAI generation
        raise NotImplementedError("LocalAI provider implementation pending")
        
    async def stream_generate(self, request: AIRequest) -> AsyncIterator[AIStreamChunk]:
        """Stream generate text using LocalAI."""
        # TODO: Implement LocalAI streaming
        raise NotImplementedError("LocalAI streaming implementation pending")
        
    async def health_check(self) -> ProviderHealth:
        """Check LocalAI provider health."""
        current_time = time.time()
        self.last_health_check = current_time
        
        return ProviderHealth(
            provider=self.provider_type,
            is_healthy=False,
            is_available=False,
            models=[],
            connection_status="not_implemented",
            last_check=current_time,
            error_message="LocalAI provider implementation pending"
        )