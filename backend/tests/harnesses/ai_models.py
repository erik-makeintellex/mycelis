"""
AI Model Testing Harnesses for MYCELIS Platform.

Comprehensive mocking and testing utilities for AI model interactions,
including Ollama, LocalAI, and cloud AI providers.
"""

import asyncio
import json
from typing import Dict, Any, List, Optional, Union, Callable
from dataclasses import dataclass, field
from unittest.mock import AsyncMock, MagicMock, patch
import httpx

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class MockAIResponse:
    """Mock response from an AI model."""
    content: str
    model: str
    tokens_used: int = 0
    latency_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AIProviderConfig:
    """Configuration for mocking AI providers."""
    provider_type: str  # 'ollama', 'localai', 'openai', 'anthropic'
    base_url: str
    available_models: List[str]
    response_latency_ms: float = 100.0
    failure_rate: float = 0.0
    rate_limit_enabled: bool = False


class MockAIProvider:
    """Mock AI model responses for testing."""
    
    def __init__(self, config: AIProviderConfig):
        self.config = config
        self.request_count = 0
        self.response_templates = {}
        self.call_history: List[Dict[str, Any]] = []
    
    def add_response_template(self, model: str, prompt_pattern: str, response: str):
        """Add a response template for specific model/prompt combinations."""
        if model not in self.response_templates:
            self.response_templates[model] = []
        
        self.response_templates[model].append({
            "pattern": prompt_pattern,
            "response": response
        })
    
    def add_standard_responses(self):
        """Add common response templates for testing."""
        for model in self.config.available_models:
            # Executive briefing responses
            self.add_response_template(
                model,
                "executive briefing",
                "# Executive Briefing: MockCorp Analysis\n\n## Key Findings\n- Market position: Strong\n- Competitive advantages: AI integration\n- Recommendations: Continue current strategy"
            )
            
            # Research responses
            self.add_response_template(
                model,
                "research",
                "Based on comprehensive research, the key insights are:\n1. Market trends favor innovation\n2. Technology adoption is accelerating\n3. Customer satisfaction remains high"
            )
            
            # Analysis responses
            self.add_response_template(
                model,
                "analysis",
                "Analysis Results:\n\nStrengths:\n- Strong market position\n- Innovative technology\n\nWeaknesses:\n- Limited market penetration\n\nOpportunities:\n- Emerging markets\n- Technology partnerships"
            )
    
    async def mock_request(self, url: str, payload: Dict[str, Any]) -> MockAIResponse:
        """Mock an AI model request."""
        self.request_count += 1
        
        # Extract prompt and model from payload
        prompt = payload.get("prompt", "")
        model = payload.get("model", self.config.available_models[0] if self.config.available_models else "default")
        
        # Record call history
        self.call_history.append({
            "url": url,
            "model": model,
            "prompt": prompt,
            "timestamp": asyncio.get_event_loop().time()
        })
        
        # Simulate latency
        if self.config.response_latency_ms > 0:
            await asyncio.sleep(self.config.response_latency_ms / 1000.0)
        
        # Check for rate limiting
        if self.config.rate_limit_enabled and self.request_count > 100:
            raise httpx.HTTPStatusError(
                "Rate limit exceeded",
                request=MagicMock(),
                response=MagicMock(status_code=429)
            )
        
        # Simulate failures
        if self.config.failure_rate > 0:
            import random
            if random.random() < self.config.failure_rate:
                raise httpx.ConnectError("Simulated AI provider connection error")
        
        # Find matching response template
        response_content = self._find_matching_response(model, prompt)
        
        return MockAIResponse(
            content=response_content,
            model=model,
            tokens_used=len(response_content.split()),
            latency_ms=self.config.response_latency_ms,
            metadata={
                "provider": self.config.provider_type,
                "request_id": f"mock_req_{self.request_count}"
            }
        )
    
    def _find_matching_response(self, model: str, prompt: str) -> str:
        """Find matching response template for model and prompt."""
        templates = self.response_templates.get(model, [])
        
        # Try to find pattern match
        for template in templates:
            if template["pattern"].lower() in prompt.lower():
                return template["response"]
        
        # Default response
        return f"Mock response from {model} for prompt: {prompt[:50]}..."
    
    def reset_history(self):
        """Reset call history and counters."""
        self.call_history.clear()
        self.request_count = 0


class AIModelTestHarness:
    """Test harness for AI model interactions."""
    
    def __init__(self):
        self.providers: Dict[str, MockAIProvider] = {}
        self.active_patches = []
    
    def register_provider(self, provider_name: str, config: AIProviderConfig):
        """Register a mock AI provider."""
        provider = MockAIProvider(config)
        provider.add_standard_responses()
        self.providers[provider_name] = provider
        
        logger.info(
            "mock_ai_provider_registered",
            provider=provider_name,
            type=config.provider_type,
            models=config.available_models
        )
    
    async def start_mocking(self):
        """Start mocking all registered providers."""
        for provider_name, provider in self.providers.items():
            config = provider.config
            
            if config.provider_type == "ollama":
                await self._mock_ollama(provider)
            elif config.provider_type == "localai":
                await self._mock_localai(provider)
            elif config.provider_type == "openai":
                await self._mock_openai(provider)
            elif config.provider_type == "anthropic":
                await self._mock_anthropic(provider)
    
    def stop_mocking(self):
        """Stop all active mocks."""
        for patch_obj in self.active_patches:
            patch_obj.stop()
        self.active_patches.clear()
    
    async def _mock_ollama(self, provider: MockAIProvider):
        """Mock Ollama API calls."""
        async def mock_ollama_request(method, url, **kwargs):
            if "/api/generate" in url:
                json_data = kwargs.get("json", {})
                response = await provider.mock_request(url, json_data)
                
                # Ollama format response
                return MagicMock(
                    status_code=200,
                    json=lambda: {
                        "response": response.content,
                        "model": response.model,
                        "done": True,
                        "context": [],
                        "total_duration": int(response.latency_ms * 1000000),  # nanoseconds
                        "load_duration": 1000000,
                        "prompt_eval_count": len(json_data.get("prompt", "").split()),
                        "eval_count": response.tokens_used
                    }
                )
            elif "/api/tags" in url:
                # List models response
                return MagicMock(
                    status_code=200,
                    json=lambda: {
                        "models": [
                            {"name": model, "size": 1000000000} 
                            for model in provider.config.available_models
                        ]
                    }
                )
        
        patch_obj = patch("httpx.AsyncClient.request", side_effect=mock_ollama_request)
        patch_obj.start()
        self.active_patches.append(patch_obj)
    
    async def _mock_localai(self, provider: MockAIProvider):
        """Mock LocalAI API calls."""
        async def mock_localai_request(method, url, **kwargs):
            if "/v1/completions" in url:
                json_data = kwargs.get("json", {})
                prompt = json_data.get("prompt", "")
                response = await provider.mock_request(url, {"prompt": prompt, "model": json_data.get("model", "")})
                
                return MagicMock(
                    status_code=200,
                    json=lambda: {
                        "choices": [{
                            "text": response.content,
                            "index": 0,
                            "finish_reason": "stop"
                        }],
                        "usage": {
                            "prompt_tokens": len(prompt.split()),
                            "completion_tokens": response.tokens_used,
                            "total_tokens": len(prompt.split()) + response.tokens_used
                        }
                    }
                )
            elif "/v1/models" in url:
                return MagicMock(
                    status_code=200,
                    json=lambda: {
                        "data": [
                            {"id": model, "object": "model"} 
                            for model in provider.config.available_models
                        ]
                    }
                )
        
        patch_obj = patch("httpx.AsyncClient.request", side_effect=mock_localai_request)
        patch_obj.start()
        self.active_patches.append(patch_obj)
    
    async def _mock_openai(self, provider: MockAIProvider):
        """Mock OpenAI API calls."""
        async def mock_openai_request(method, url, **kwargs):
            if "/v1/chat/completions" in url:
                json_data = kwargs.get("json", {})
                messages = json_data.get("messages", [])
                prompt = " ".join([msg.get("content", "") for msg in messages])
                response = await provider.mock_request(url, {"prompt": prompt, "model": json_data.get("model", "")})
                
                return MagicMock(
                    status_code=200,
                    json=lambda: {
                        "choices": [{
                            "message": {
                                "role": "assistant",
                                "content": response.content
                            },
                            "finish_reason": "stop",
                            "index": 0
                        }],
                        "usage": {
                            "prompt_tokens": len(prompt.split()),
                            "completion_tokens": response.tokens_used,
                            "total_tokens": len(prompt.split()) + response.tokens_used
                        },
                        "model": response.model
                    }
                )
        
        patch_obj = patch("httpx.AsyncClient.request", side_effect=mock_openai_request)
        patch_obj.start()
        self.active_patches.append(patch_obj)
    
    async def _mock_anthropic(self, provider: MockAIProvider):
        """Mock Anthropic API calls."""
        async def mock_anthropic_request(method, url, **kwargs):
            if "/v1/messages" in url:
                json_data = kwargs.get("json", {})
                messages = json_data.get("messages", [])
                prompt = " ".join([msg.get("content", "") for msg in messages])
                response = await provider.mock_request(url, {"prompt": prompt, "model": json_data.get("model", "")})
                
                return MagicMock(
                    status_code=200,
                    json=lambda: {
                        "content": [{
                            "type": "text",
                            "text": response.content
                        }],
                        "model": response.model,
                        "role": "assistant",
                        "usage": {
                            "input_tokens": len(prompt.split()),
                            "output_tokens": response.tokens_used
                        }
                    }
                )
        
        patch_obj = patch("httpx.AsyncClient.request", side_effect=mock_anthropic_request)
        patch_obj.start()
        self.active_patches.append(patch_obj)
    
    def get_provider_stats(self, provider_name: str) -> Dict[str, Any]:
        """Get statistics for a mock provider."""
        provider = self.providers.get(provider_name)
        if not provider:
            return {}
        
        return {
            "request_count": provider.request_count,
            "call_history": provider.call_history,
            "available_models": provider.config.available_models,
            "failure_rate": provider.config.failure_rate,
            "average_latency_ms": provider.config.response_latency_ms
        }
    
    def assert_ai_calls_made(self, provider_name: str, min_calls: int = 1):
        """Assert that minimum number of AI calls were made."""
        provider = self.providers.get(provider_name)
        if not provider:
            raise AssertionError(f"Provider {provider_name} not found")
        
        assert provider.request_count >= min_calls, (
            f"Expected at least {min_calls} calls to {provider_name}, "
            f"but got {provider.request_count}"
        )
    
    def assert_model_used(self, provider_name: str, model_name: str):
        """Assert that specific model was used."""
        provider = self.providers.get(provider_name)
        if not provider:
            raise AssertionError(f"Provider {provider_name} not found")
        
        models_used = [call["model"] for call in provider.call_history]
        assert model_name in models_used, (
            f"Model {model_name} was not used. Used models: {models_used}"
        )


# Convenience functions for common test setups

def create_ollama_test_harness(
    models: List[str] = None,
    latency_ms: float = 50.0,
    failure_rate: float = 0.0
) -> AIModelTestHarness:
    """Create test harness with Ollama provider."""
    if models is None:
        models = ["llama2:7b", "codellama:13b", "mixtral:8x7b"]
    
    harness = AIModelTestHarness()
    config = AIProviderConfig(
        provider_type="ollama",
        base_url="http://localhost:11434",
        available_models=models,
        response_latency_ms=latency_ms,
        failure_rate=failure_rate
    )
    harness.register_provider("ollama", config)
    return harness


def create_multi_provider_harness() -> AIModelTestHarness:
    """Create test harness with multiple AI providers."""
    harness = AIModelTestHarness()
    
    # Ollama
    harness.register_provider("ollama", AIProviderConfig(
        provider_type="ollama",
        base_url="http://localhost:11434",
        available_models=["llama2:7b", "codellama:13b"],
        response_latency_ms=100.0
    ))
    
    # LocalAI
    harness.register_provider("localai", AIProviderConfig(
        provider_type="localai",
        base_url="http://localhost:8080",
        available_models=["gpt-3.5-turbo", "text-davinci-003"],
        response_latency_ms=150.0
    ))
    
    # OpenAI (for cloud testing)
    harness.register_provider("openai", AIProviderConfig(
        provider_type="openai",
        base_url="https://api.openai.com",
        available_models=["gpt-4", "gpt-3.5-turbo"],
        response_latency_ms=200.0,
        rate_limit_enabled=True
    ))
    
    return harness