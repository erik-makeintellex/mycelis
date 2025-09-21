"""
External Provider Models for Secure External AI Integration.

SQLAlchemy models for storing external AI provider configurations and credentials
for the External Agent Gateway with encrypted API key storage.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Column, DateTime, String, Text, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class ExternalProvider(Base):
    """
    External AI Provider configuration for the External Agent Gateway.

    This table stores configuration and encrypted credentials for external
    AI providers like Anthropic, OpenAI, Google, etc. The External Agent
    Gateway uses this information to route requests securely.
    """
    __tablename__ = "external_providers"

    # Primary Key
    provider_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Provider Identity
    name = Column(String(255), nullable=False, index=True)  # e.g., "Anthropic Production"
    provider_type = Column(String(50), nullable=False, index=True)  # e.g., "anthropic", "openai"
    description = Column(Text, nullable=True)  # Human-readable description

    # API Configuration
    api_endpoint = Column(String(500), nullable=True)  # Custom API endpoint URL
    encrypted_api_key = Column(Text, nullable=False)  # Encrypted API key
    api_key_hash = Column(String(64), nullable=False)  # SHA-256 hash for verification

    # Provider Configuration
    model_mapping = Column(JSONB, default=lambda: {})
    """
    Mapping of internal model names to provider-specific models:
    {
        "claude-3-sonnet": "claude-3-sonnet-20240229",
        "claude-3-haiku": "claude-3-haiku-20240307"
    }
    """

    # Rate Limiting and Quotas
    rate_limits = Column(JSONB, default=lambda: {})
    """
    Rate limiting configuration:
    {
        "requests_per_minute": 60,
        "tokens_per_minute": 100000,
        "concurrent_requests": 5
    }
    """

    # Provider Status
    is_active = Column(Boolean, default=True, index=True)  # Whether provider is available
    last_health_check = Column(DateTime(timezone=True), nullable=True)
    health_status = Column(String(20), default="unknown")  # "healthy", "degraded", "down", "unknown"

    # Usage Tracking
    total_requests = Column(JSONB, default=lambda: {"count": 0, "last_reset": None})
    total_tokens = Column(JSONB, default=lambda: {"input": 0, "output": 0, "last_reset": None})

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Ownership
    created_by = Column(String(255), nullable=True)  # User who configured this provider

    def __init__(self, **kwargs):
        # Generate UUID if not provided
        if 'provider_id' not in kwargs:
            kwargs['provider_id'] = uuid.uuid4()
        super().__init__(**kwargs)
        if self.model_mapping is None:
            self.model_mapping = {}
        if self.rate_limits is None:
            self.rate_limits = {}
        if self.total_requests is None:
            self.total_requests = {"count": 0, "last_reset": None}
        if self.total_tokens is None:
            self.total_tokens = {"input": 0, "output": 0, "last_reset": None}

    def __repr__(self):
        return f"<ExternalProvider(provider_id={self.provider_id}, name='{self.name}', type='{self.provider_type}')>"


class GuardianConfiguration(Base):
    """
    Guardian Agent configuration for monitoring and audit settings.

    This table stores the configuration for the Guardian Agent monitoring
    service, including which subjects to monitor and audit policies.
    """
    __tablename__ = "guardian_configurations"

    # Primary Key (singleton configuration)
    config_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Monitoring Configuration
    is_enabled = Column(Boolean, default=True, nullable=False)
    monitor_all_subjects = Column(Boolean, default=True, nullable=False)
    monitored_subjects = Column(JSONB, default=lambda: ["mycelis.teams.>"])
    """
    List of NATS subjects to monitor:
    ["mycelis.teams.>", "mycelis.gateway.>", "task.agent.>"]
    """

    # Audit Configuration
    audit_log_retention_days = Column(JSONB, default=lambda: 30, nullable=False)
    audit_log_path = Column(String(500), nullable=True)

    # Alert Rules
    alert_rules = Column(JSONB, default=lambda: [])
    """
    Alert rules configuration:
    [
        {
            "rule_name": "high_error_rate",
            "condition": "error_rate > 0.1",
            "action": "alert"
        }
    ]
    """

    # Performance Settings
    max_audit_entries_per_file = Column(JSONB, default=lambda: 10000)
    audit_batch_size = Column(JSONB, default=lambda: 100)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __init__(self, **kwargs):
        if 'config_id' not in kwargs:
            kwargs['config_id'] = uuid.uuid4()
        super().__init__(**kwargs)
        if self.monitored_subjects is None:
            self.monitored_subjects = ["mycelis.teams.>"]
        if self.alert_rules is None:
            self.alert_rules = []

    def __repr__(self):
        return f"<GuardianConfiguration(config_id={self.config_id}, enabled={self.is_enabled})>"


class ExternalTeamComposition(Base):
    """
    Team composition with external agents for multi-provider workflows.

    This table stores team configurations that include both local agent
    personas and external provider agents for hybrid workflows.
    """
    __tablename__ = "external_team_compositions"

    # Primary Key
    team_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    # Team Identity
    team_name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)

    # Team Configuration
    external_agents = Column(JSONB, default=lambda: [])
    """
    External agents configuration:
    [
        {
            "provider_id": "uuid",
            "role": "researcher",
            "model_override": "claude-3-sonnet",
            "parameters": {"temperature": 0.7}
        }
    ]
    """

    local_agents = Column(JSONB, default=lambda: [])
    """
    Local agent personas configuration:
    [
        {
            "persona_id": "uuid",
            "role": "analyzer"
        }
    ]
    """

    # Workflow Configuration
    workflow_sequence = Column(JSONB, default=lambda: [])
    """
    Execution sequence for team workflow:
    ["researcher", "analyzer", "writer", "reviewer"]
    """

    # Role Assignments
    team_lead_role = Column(String(50), nullable=True)  # "researcher", "analyzer", etc.
    lead_communicator_role = Column(String(50), nullable=True)  # Final output role

    # Team Status
    is_active = Column(Boolean, default=True, index=True)
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    usage_count = Column(JSONB, default=lambda: 0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Ownership
    created_by = Column(String(255), nullable=True)

    def __init__(self, **kwargs):
        if 'team_id' not in kwargs:
            kwargs['team_id'] = uuid.uuid4()
        super().__init__(**kwargs)
        if self.external_agents is None:
            self.external_agents = []
        if self.local_agents is None:
            self.local_agents = []
        if self.workflow_sequence is None:
            self.workflow_sequence = []
        if self.usage_count is None:
            self.usage_count = 0

    def __repr__(self):
        return f"<ExternalTeamComposition(team_id={self.team_id}, name='{self.team_name}')>"


# Add foreign key relationship to AgentPersona for external providers
# This will be added via migration to maintain backward compatibility
class AgentPersonaExternalProvider(Base):
    """
    Junction table linking AgentPersona to ExternalProvider for hybrid agents.

    This table allows agent personas to optionally use external providers
    instead of local models for AI inference.
    """
    __tablename__ = "agent_persona_external_providers"

    # Composite Primary Key
    persona_id = Column(UUID(as_uuid=True), ForeignKey('agent_personas.persona_id'), primary_key=True)
    provider_id = Column(UUID(as_uuid=True), ForeignKey('external_providers.provider_id'), primary_key=True)

    # Configuration
    model_override = Column(String(100), nullable=True)  # Override default model
    is_primary = Column(Boolean, default=False)  # Whether this is the primary provider for this persona

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<AgentPersonaExternalProvider(persona_id={self.persona_id}, provider_id={self.provider_id})>"