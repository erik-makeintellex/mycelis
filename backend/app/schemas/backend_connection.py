"""
Pydantic schemas for Backend Connection management.

These schemas handle validation and serialization for:
- Creating new backend connections (vLLM, Ollama, LM Studio, External APIs)
- Updating existing connections
- Response models for API endpoints
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from pydantic import BaseModel, Field, validator


class VLLMConfig(BaseModel):
    """vLLM-specific configuration parameters."""
    served_model_name: Optional[str] = Field(None, description="Model name to serve")
    tensor_parallel_size: Optional[int] = Field(1, description="Number of tensor parallel replicas")
    gpu_memory_utilization: Optional[float] = Field(0.9, description="GPU memory utilization ratio")
    max_model_len: Optional[int] = Field(4096, description="Maximum sequence length")
    disable_log_stats: Optional[bool] = Field(False, description="Disable logging statistics")
    api_version: Optional[str] = Field("v1", description="API version")
    chat_template: Optional[str] = Field(None, description="Custom chat template")
    enable_prefix_caching: Optional[bool] = Field(True, description="Enable prefix caching")
    max_seq_len_to_capture: Optional[int] = Field(8192, description="Maximum sequence length to capture")


class OllamaConfig(BaseModel):
    """Ollama-specific configuration parameters."""
    keep_alive: Optional[str] = Field("5m", description="Keep model loaded duration")
    num_ctx: Optional[int] = Field(2048, description="Context window size")
    num_gpu: Optional[int] = Field(1, description="Number of GPUs to use")
    num_thread: Optional[int] = Field(4, description="Number of threads")
    repeat_penalty: Optional[float] = Field(1.1, description="Repeat penalty")
    temperature: Optional[float] = Field(0.7, description="Sampling temperature")
    top_k: Optional[int] = Field(40, description="Top-k sampling")
    top_p: Optional[float] = Field(0.9, description="Top-p sampling")
    stream: Optional[bool] = Field(True, description="Enable streaming")
    format: Optional[str] = Field(None, description="Response format (json, etc.)")


class LMStudioConfig(BaseModel):
    """LM Studio-specific configuration parameters."""
    max_tokens: Optional[int] = Field(4096, description="Maximum tokens in response")
    temperature: Optional[float] = Field(0.7, description="Sampling temperature")
    top_p: Optional[float] = Field(0.9, description="Top-p sampling")
    frequency_penalty: Optional[float] = Field(0.0, description="Frequency penalty")
    presence_penalty: Optional[float] = Field(0.0, description="Presence penalty")
    stop: Optional[List[str]] = Field(default_factory=list, description="Stop sequences")
    stream: Optional[bool] = Field(False, description="Enable streaming")
    tools_enabled: Optional[bool] = Field(True, description="Enable tool use")
    local_server_path: Optional[str] = Field(None, description="Path to LM Studio executable")


class ExternalAPIConfig(BaseModel):
    """External API-specific configuration parameters."""
    provider_type: Optional[str] = Field(None, description="API provider type")
    api_version: Optional[str] = Field(None, description="API version")
    max_tokens: Optional[int] = Field(4096, description="Maximum tokens")
    timeout: Optional[int] = Field(30, description="Request timeout in seconds")
    retry_attempts: Optional[int] = Field(3, description="Number of retry attempts")
    rate_limit_rpm: Optional[int] = Field(60, description="Rate limit requests per minute")
    rate_limit_tpm: Optional[int] = Field(100000, description="Rate limit tokens per minute")


class AvailableModel(BaseModel):
    """Model information for a backend connection."""
    model_id: str = Field(..., description="Model identifier")
    display_name: str = Field(..., description="Human-readable model name")
    context_length: Optional[int] = Field(None, description="Maximum context length")
    capabilities: List[str] = Field(default_factory=list, description="Model capabilities")


class HealthDetails(BaseModel):
    """Health check details for a backend connection."""
    response_time_ms: Optional[float] = Field(None, description="Last response time in milliseconds")
    last_error: Optional[str] = Field(None, description="Last error message")
    uptime_percentage: Optional[float] = Field(None, description="Uptime percentage")
    model_availability: List[str] = Field(default_factory=list, description="Available models")


class UsageStats(BaseModel):
    """Usage statistics for a backend connection."""
    daily_requests: Optional[int] = Field(0, description="Daily request count")
    monthly_tokens: Optional[int] = Field(0, description="Monthly token count")
    peak_concurrent: Optional[int] = Field(0, description="Peak concurrent requests")
    last_reset: Optional[datetime] = Field(None, description="Last statistics reset")


class BackendConnectionBase(BaseModel):
    """Base schema for backend connection data."""
    name: str = Field(..., description="Connection name", min_length=1, max_length=255)
    description: Optional[str] = Field(None, description="Connection description")
    connection_type: str = Field(..., description="Connection type (vllm, ollama, lm_studio, external_api)")

    # Connection settings
    host: Optional[str] = Field(None, description="Host address")
    port: Optional[int] = Field(None, description="Port number", ge=1, le=65535)
    base_url: Optional[str] = Field(None, description="Base URL for API")

    # Authentication
    api_key: Optional[str] = Field(None, description="API key (will be encrypted)")
    auth_header: Optional[str] = Field(None, description="Custom auth header name")

    # SSL/Security
    use_ssl: Optional[bool] = Field(False, description="Use SSL/TLS")
    verify_ssl: Optional[bool] = Field(True, description="Verify SSL certificates")

    # Configuration objects
    vllm_config: Optional[VLLMConfig] = Field(None, description="vLLM-specific configuration")
    ollama_config: Optional[OllamaConfig] = Field(None, description="Ollama-specific configuration")
    lm_studio_config: Optional[LMStudioConfig] = Field(None, description="LM Studio-specific configuration")
    external_api_config: Optional[ExternalAPIConfig] = Field(None, description="External API-specific configuration")

    # Available models
    available_models: List[AvailableModel] = Field(default_factory=list, description="Available models")

    # Limits and settings
    max_concurrent_requests: Optional[int] = Field(5, description="Maximum concurrent requests", ge=1)
    rate_limit_per_minute: Optional[int] = Field(None, description="Rate limit per minute", ge=1)
    token_limit_per_minute: Optional[int] = Field(None, description="Token limit per minute", ge=1)

    @validator('connection_type')
    def validate_connection_type(cls, v):
        allowed_types = ['vllm', 'ollama', 'lm_studio', 'external_api']
        if v not in allowed_types:
            raise ValueError(f'connection_type must be one of {allowed_types}')
        return v

    @validator('base_url')
    def validate_base_url(cls, v):
        if v and not (v.startswith('http://') or v.startswith('https://')):
            raise ValueError('base_url must start with http:// or https://')
        return v


class BackendConnectionCreate(BackendConnectionBase):
    """Schema for creating a new backend connection."""
    pass


class BackendConnectionUpdate(BaseModel):
    """Schema for updating an existing backend connection."""
    name: Optional[str] = Field(None, description="Connection name", min_length=1, max_length=255)
    description: Optional[str] = Field(None, description="Connection description")

    # Connection settings
    host: Optional[str] = Field(None, description="Host address")
    port: Optional[int] = Field(None, description="Port number", ge=1, le=65535)
    base_url: Optional[str] = Field(None, description="Base URL for API")

    # Authentication
    api_key: Optional[str] = Field(None, description="API key (will be encrypted)")
    auth_header: Optional[str] = Field(None, description="Custom auth header name")

    # SSL/Security
    use_ssl: Optional[bool] = Field(None, description="Use SSL/TLS")
    verify_ssl: Optional[bool] = Field(None, description="Verify SSL certificates")

    # Configuration objects
    vllm_config: Optional[VLLMConfig] = Field(None, description="vLLM-specific configuration")
    ollama_config: Optional[OllamaConfig] = Field(None, description="Ollama-specific configuration")
    lm_studio_config: Optional[LMStudioConfig] = Field(None, description="LM Studio-specific configuration")
    external_api_config: Optional[ExternalAPIConfig] = Field(None, description="External API-specific configuration")

    # Available models
    available_models: Optional[List[AvailableModel]] = Field(None, description="Available models")

    # Status
    is_active: Optional[bool] = Field(None, description="Whether connection is active")

    # Limits and settings
    max_concurrent_requests: Optional[int] = Field(None, description="Maximum concurrent requests", ge=1)
    rate_limit_per_minute: Optional[int] = Field(None, description="Rate limit per minute", ge=1)
    token_limit_per_minute: Optional[int] = Field(None, description="Token limit per minute", ge=1)

    @validator('base_url')
    def validate_base_url(cls, v):
        if v and not (v.startswith('http://') or v.startswith('https://')):
            raise ValueError('base_url must start with http:// or https://')
        return v


class BackendConnectionResponse(BackendConnectionBase):
    """Schema for backend connection API responses."""
    connection_id: UUID = Field(..., description="Unique connection identifier")

    # Status and health
    is_active: bool = Field(..., description="Whether connection is active")
    last_health_check: Optional[datetime] = Field(None, description="Last health check timestamp")
    health_status: str = Field(..., description="Health status")
    health_details: HealthDetails = Field(default_factory=HealthDetails, description="Health check details")

    # Performance metrics
    avg_response_time_ms: Optional[float] = Field(None, description="Average response time")
    total_requests: int = Field(0, description="Total requests made")
    successful_requests: int = Field(0, description="Successful requests")
    failed_requests: int = Field(0, description="Failed requests")
    usage_stats: UsageStats = Field(default_factory=UsageStats, description="Usage statistics")

    # Timestamps
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    last_used_at: Optional[datetime] = Field(None, description="Last usage timestamp")
    created_by: Optional[str] = Field(None, description="Creator identifier")

    class Config:
        from_attributes = True


class BackendConnectionList(BaseModel):
    """Schema for listing backend connections."""
    connections: List[BackendConnectionResponse] = Field(..., description="List of backend connections")
    total: int = Field(..., description="Total number of connections")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Page size")


class BackendConnectionTemplate(BaseModel):
    """Schema for backend connection templates."""
    template_id: Optional[UUID] = Field(None, description="Template identifier")
    name: str = Field(..., description="Template name")
    description: Optional[str] = Field(None, description="Template description")
    connection_type: str = Field(..., description="Connection type")
    category: Optional[str] = Field(None, description="Template category")
    default_config: Dict[str, Any] = Field(..., description="Default configuration")
    is_system_template: bool = Field(False, description="Whether this is a system template")
    usage_count: int = Field(0, description="Number of times used")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    created_by: Optional[str] = Field(None, description="Creator identifier")

    class Config:
        from_attributes = True


class HealthCheckResponse(BaseModel):
    """Schema for health check responses."""
    connection_id: UUID = Field(..., description="Connection identifier")
    status: str = Field(..., description="Health status")
    response_time_ms: Optional[float] = Field(None, description="Response time in milliseconds")
    available_models: List[str] = Field(default_factory=list, description="Available models")
    error_message: Optional[str] = Field(None, description="Error message if unhealthy")
    checked_at: datetime = Field(..., description="Health check timestamp")


class TestConnectionRequest(BaseModel):
    """Schema for testing backend connections."""
    test_message: str = Field("Hello, this is a test message.", description="Test message to send")
    model_override: Optional[str] = Field(None, description="Override model for testing")


class TestConnectionResponse(BaseModel):
    """Schema for test connection responses."""
    success: bool = Field(..., description="Whether test was successful")
    response_time_ms: float = Field(..., description="Response time in milliseconds")
    response_text: Optional[str] = Field(None, description="Response from the backend")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    model_used: Optional[str] = Field(None, description="Model that was used for testing")