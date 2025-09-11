"""
CAL Model Definitions for MYCELIS Platform.

Defines data models for AI models, providers, and capabilities in the
Cognitive Abstraction Layer. These models provide type safety and 
validation for AI interactions across the platform.
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from uuid import UUID


class ModelProvider(str, Enum):
    """Supported AI model providers."""
    OLLAMA = "ollama"
    OPENAI = "openai" 
    ANTHROPIC = "anthropic"
    LOCAL_AI = "localai"
    HUGGINGFACE = "huggingface"


class ModelCapability(str, Enum):
    """AI model capabilities."""
    TEXT_GENERATION = "text_generation"
    TEXT_COMPLETION = "text_completion"
    CHAT_COMPLETION = "chat_completion"
    SUMMARIZATION = "summarization"
    QUESTION_ANSWERING = "question_answering"
    CODE_GENERATION = "code_generation"
    ANALYSIS = "analysis"
    REASONING = "reasoning"
    TOOL_USE = "tool_use"
    FUNCTION_CALLING = "function_calling"


class ModelConfig(BaseModel):
    """Configuration for AI model inference."""
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(None, ge=1, description="Maximum tokens to generate")
    top_p: Optional[float] = Field(None, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    top_k: Optional[int] = Field(None, ge=1, description="Top-k sampling parameter")
    frequency_penalty: float = Field(0.0, ge=-2.0, le=2.0, description="Frequency penalty")
    presence_penalty: float = Field(0.0, ge=-2.0, le=2.0, description="Presence penalty")
    stop_sequences: List[str] = Field(default_factory=list, description="Stop sequences")
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")
    stream: bool = Field(False, description="Enable response streaming")
    

class AIModel(BaseModel):
    """AI model definition."""
    id: str = Field(..., description="Unique model identifier")
    name: str = Field(..., description="Human-readable model name")
    provider: ModelProvider = Field(..., description="Model provider")
    capabilities: List[ModelCapability] = Field(..., description="Model capabilities")
    context_length: int = Field(..., description="Maximum context length in tokens")
    is_local: bool = Field(..., description="Whether model runs locally")
    is_available: bool = Field(True, description="Whether model is currently available")
    config: ModelConfig = Field(default_factory=ModelConfig, description="Default model configuration")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional model metadata")
    
    class Config:
        json_encoders = {
            ModelProvider: lambda v: v.value,
            ModelCapability: lambda v: [cap.value for cap in v] if isinstance(v, list) else v.value
        }


class ChatMessage(BaseModel):
    """Chat message for conversational AI interactions."""
    role: str = Field(..., description="Message role (user, assistant, system)")
    content: str = Field(..., description="Message content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional message metadata")
    

class AIRequest(BaseModel):
    """Request for AI model inference."""
    model_id: str = Field(..., description="Model to use for inference")
    prompt: Optional[str] = Field(None, description="Text prompt for completion")
    messages: Optional[List[ChatMessage]] = Field(None, description="Chat messages for conversation")
    config: Optional[ModelConfig] = Field(None, description="Override model configuration")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context")
    request_id: Optional[str] = Field(None, description="Optional request tracking ID")
    

class AIResponse(BaseModel):
    """Response from AI model inference."""
    request_id: Optional[str] = Field(None, description="Request tracking ID")
    model_id: str = Field(..., description="Model used for inference")
    content: str = Field(..., description="Generated content")
    finish_reason: str = Field(..., description="Reason for completion (stop, length, etc.)")
    usage: Dict[str, int] = Field(default_factory=dict, description="Token usage statistics")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional response metadata")
    created_at: float = Field(..., description="Response timestamp")
    

class AIStreamChunk(BaseModel):
    """Streaming response chunk from AI model."""
    request_id: Optional[str] = Field(None, description="Request tracking ID")
    model_id: str = Field(..., description="Model used for inference")
    content_delta: str = Field(..., description="Incremental content")
    is_final: bool = Field(False, description="Whether this is the final chunk")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Chunk metadata")
    

class ModelHealth(BaseModel):
    """Health status of an AI model."""
    model_id: str = Field(..., description="Model identifier")
    is_healthy: bool = Field(..., description="Whether model is healthy")
    is_available: bool = Field(..., description="Whether model is available for use")
    response_time_ms: Optional[float] = Field(None, description="Average response time")
    error_rate: Optional[float] = Field(None, description="Error rate percentage")
    last_check: float = Field(..., description="Last health check timestamp")
    error_message: Optional[str] = Field(None, description="Last error message")
    

class ProviderHealth(BaseModel):
    """Health status of an AI provider."""
    provider: ModelProvider = Field(..., description="Provider identifier")
    is_healthy: bool = Field(..., description="Whether provider is healthy")
    is_available: bool = Field(..., description="Whether provider is available")
    models: List[ModelHealth] = Field(default_factory=list, description="Model health statuses")
    connection_status: str = Field(..., description="Connection status")
    last_check: float = Field(..., description="Last health check timestamp")
    error_message: Optional[str] = Field(None, description="Last error message")


# Pre-defined model configurations for common models
OLLAMA_MODELS = {
    "llama2": AIModel(
        id="llama2",
        name="Llama 2",
        provider=ModelProvider.OLLAMA,
        capabilities=[
            ModelCapability.TEXT_GENERATION,
            ModelCapability.CHAT_COMPLETION,
            ModelCapability.SUMMARIZATION,
            ModelCapability.QUESTION_ANSWERING
        ],
        context_length=4096,
        is_local=True,
        metadata={"size": "7B", "family": "llama"}
    ),
    "codellama": AIModel(
        id="codellama",
        name="Code Llama",
        provider=ModelProvider.OLLAMA,
        capabilities=[
            ModelCapability.CODE_GENERATION,
            ModelCapability.TEXT_GENERATION,
            ModelCapability.CHAT_COMPLETION
        ],
        context_length=16384,
        is_local=True,
        metadata={"size": "7B", "family": "codellama", "specialization": "code"}
    )
}

OPENAI_MODELS = {
    "gpt-4": AIModel(
        id="gpt-4",
        name="GPT-4",
        provider=ModelProvider.OPENAI,
        capabilities=[
            ModelCapability.TEXT_GENERATION,
            ModelCapability.CHAT_COMPLETION,
            ModelCapability.SUMMARIZATION,
            ModelCapability.QUESTION_ANSWERING,
            ModelCapability.ANALYSIS,
            ModelCapability.REASONING,
            ModelCapability.FUNCTION_CALLING
        ],
        context_length=8192,
        is_local=False,
        metadata={"family": "gpt-4", "version": "gpt-4"}
    ),
    "gpt-3.5-turbo": AIModel(
        id="gpt-3.5-turbo",
        name="GPT-3.5 Turbo",
        provider=ModelProvider.OPENAI,
        capabilities=[
            ModelCapability.TEXT_GENERATION,
            ModelCapability.CHAT_COMPLETION,
            ModelCapability.SUMMARIZATION,
            ModelCapability.QUESTION_ANSWERING,
            ModelCapability.FUNCTION_CALLING
        ],
        context_length=16385,
        is_local=False,
        metadata={"family": "gpt-3.5", "version": "gpt-3.5-turbo"}
    )
}