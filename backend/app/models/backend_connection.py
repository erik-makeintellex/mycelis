"""
Backend Connection Models for Multi-Provider Agent Infrastructure.

Enhanced models to support vLLM, Ollama, LM Studio, and external API providers
with specific configuration parameters for each backend type.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Column, DateTime, String, Text, Boolean, Integer, Float
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.sql import func

from app.core.database import Base


class BackendConnection(Base):
    """
    Backend Connection configuration for various AI provider types.

    This table stores connection details and configuration parameters for:
    - vLLM servers (OpenAI-compatible endpoints)
    - Ollama local installations (REST API)
    - LM Studio local servers (localhost:1234)
    - External API providers (Anthropic, OpenAI, Google)
    """
    __tablename__ = "backend_connections"

    # Primary Key
    connection_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Connection Identity
    name = Column(String(255), nullable=False, index=True)  # e.g., "Production vLLM Server"
    description = Column(Text, nullable=True)  # Human-readable description
    connection_type = Column(String(50), nullable=False, index=True)  # "vllm", "ollama", "lm_studio", "external_api"

    # Base Connection Settings
    host = Column(String(255), nullable=True)  # For local servers: localhost, IP address
    port = Column(Integer, nullable=True)  # Port number
    base_url = Column(String(500), nullable=True)  # Full base URL for APIs

    # Authentication
    api_key = Column(Text, nullable=True)  # For external APIs (encrypted)
    api_key_hash = Column(String(64), nullable=True)  # SHA-256 hash for verification
    auth_header = Column(String(100), nullable=True)  # Custom auth header name

    # SSL/Security
    use_ssl = Column(Boolean, default=False)
    verify_ssl = Column(Boolean, default=True)

    # vLLM Specific Configuration
    vllm_config = Column(JSONB, default=lambda: {})
    """
    vLLM-specific configuration:
    {
        "served_model_name": "llama-2-7b-chat",
        "tensor_parallel_size": 1,
        "gpu_memory_utilization": 0.9,
        "max_model_len": 4096,
        "disable_log_stats": false,
        "api_version": "v1",
        "chat_template": "custom_template",
        "enable_prefix_caching": true,
        "max_seq_len_to_capture": 8192
    }
    """

    # Ollama Specific Configuration
    ollama_config = Column(JSONB, default=lambda: {})
    """
    Ollama-specific configuration:
    {
        "keep_alive": "5m",
        "num_ctx": 2048,
        "num_gpu": 1,
        "num_thread": 4,
        "repeat_penalty": 1.1,
        "temperature": 0.7,
        "top_k": 40,
        "top_p": 0.9,
        "stream": true,
        "format": "json"
    }
    """

    # LM Studio Specific Configuration
    lm_studio_config = Column(JSONB, default=lambda: {})
    """
    LM Studio-specific configuration:
    {
        "max_tokens": 4096,
        "temperature": 0.7,
        "top_p": 0.9,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0,
        "stop": [],
        "stream": false,
        "tools_enabled": true,
        "local_server_path": "/Applications/LM Studio.app"
    }
    """

    # External API Specific Configuration
    external_api_config = Column(JSONB, default=lambda: {})
    """
    External API-specific configuration:
    {
        "provider_type": "anthropic",
        "api_version": "2023-06-01",
        "max_tokens": 4096,
        "timeout": 30,
        "retry_attempts": 3,
        "rate_limit_rpm": 60,
        "rate_limit_tpm": 100000
    }
    """

    # Available Models
    available_models = Column(JSONB, default=lambda: [])
    """
    List of available models for this backend:
    [
        {
            "model_id": "llama-2-7b-chat",
            "display_name": "Llama 2 7B Chat",
            "context_length": 4096,
            "capabilities": ["chat", "completion"]
        }
    ]
    """

    # Connection Health and Status
    is_active = Column(Boolean, default=True, index=True)
    last_health_check = Column(DateTime(timezone=True), nullable=True)
    health_status = Column(String(20), default="unknown")  # "healthy", "degraded", "down", "unknown"
    health_details = Column(JSONB, default=lambda: {})
    """
    Health check details:
    {
        "response_time_ms": 250,
        "last_error": null,
        "uptime_percentage": 99.5,
        "model_availability": ["model1", "model2"]
    }
    """

    # Performance Metrics
    avg_response_time_ms = Column(Float, nullable=True)
    total_requests = Column(Integer, default=0)
    successful_requests = Column(Integer, default=0)
    failed_requests = Column(Integer, default=0)

    # Usage Tracking
    usage_stats = Column(JSONB, default=lambda: {})
    """
    Usage statistics:
    {
        "daily_requests": 150,
        "monthly_tokens": 50000,
        "peak_concurrent": 5,
        "last_reset": "2024-01-01T00:00:00Z"
    }
    """

    # Limits and Quotas
    max_concurrent_requests = Column(Integer, default=5)
    rate_limit_per_minute = Column(Integer, nullable=True)
    token_limit_per_minute = Column(Integer, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_used_at = Column(DateTime(timezone=True), nullable=True)

    # Ownership
    created_by = Column(String(255), nullable=True)

    def __init__(self, **kwargs):
        if 'connection_id' not in kwargs:
            kwargs['connection_id'] = uuid.uuid4()
        super().__init__(**kwargs)

        # Initialize config objects if None
        if self.vllm_config is None:
            self.vllm_config = {}
        if self.ollama_config is None:
            self.ollama_config = {}
        if self.lm_studio_config is None:
            self.lm_studio_config = {}
        if self.external_api_config is None:
            self.external_api_config = {}
        if self.available_models is None:
            self.available_models = []
        if self.health_details is None:
            self.health_details = {}
        if self.usage_stats is None:
            self.usage_stats = {}

    def __repr__(self):
        return f"<BackendConnection(connection_id={self.connection_id}, name='{self.name}', type='{self.connection_type}')>"


class AgentPersonaConnection(Base):
    """
    Junction table linking AgentPersona to BackendConnection.

    This allows agents to be configured with specific backend connections
    instead of storing connection details directly in the persona.
    """
    __tablename__ = "agent_persona_connections"

    # Composite Primary Key
    persona_id = Column(UUID(as_uuid=True), primary_key=True)
    connection_id = Column(UUID(as_uuid=True), primary_key=True)

    # Connection Configuration
    model_override = Column(String(100), nullable=True)  # Override default model for this persona
    is_primary = Column(Boolean, default=True)  # Whether this is the primary connection
    is_fallback = Column(Boolean, default=False)  # Whether to use as fallback
    priority = Column(Integer, default=1)  # Priority order (1 = highest)

    # Model Parameters Override
    model_parameters = Column(JSONB, default=lambda: {})
    """
    Persona-specific model parameters:
    {
        "temperature": 0.7,
        "max_tokens": 2048,
        "top_p": 0.9,
        "frequency_penalty": 0.0
    }
    """

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<AgentPersonaConnection(persona_id={self.persona_id}, connection_id={self.connection_id})>"


class BackendConnectionTemplate(Base):
    """
    Templates for common backend connection configurations.

    Pre-configured templates for popular setups to simplify connection creation.
    """
    __tablename__ = "backend_connection_templates"

    # Primary Key
    template_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Template Identity
    name = Column(String(255), nullable=False, index=True)  # e.g., "Local Ollama Setup"
    description = Column(Text, nullable=True)
    connection_type = Column(String(50), nullable=False, index=True)
    category = Column(String(100), nullable=True)  # "local", "cloud", "enterprise"

    # Template Configuration
    default_config = Column(JSONB, nullable=False)
    """
    Default configuration template:
    {
        "host": "localhost",
        "port": 11434,
        "use_ssl": false,
        "ollama_config": {
            "keep_alive": "5m",
            "temperature": 0.7
        }
    }
    """

    # Template Metadata
    is_system_template = Column(Boolean, default=False)  # System vs user templates
    usage_count = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Ownership
    created_by = Column(String(255), nullable=True)

    def __init__(self, **kwargs):
        if 'template_id' not in kwargs:
            kwargs['template_id'] = uuid.uuid4()
        super().__init__(**kwargs)
        if self.default_config is None:
            self.default_config = {}

    def __repr__(self):
        return f"<BackendConnectionTemplate(template_id={self.template_id}, name='{self.name}')>"