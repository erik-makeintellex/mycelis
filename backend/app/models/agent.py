"""
Agent Persona Models for Interactive AI Agent Runtime.

SQLAlchemy models for storing agent persona definitions that drive
the Generic Agent Runtime with actual AI model integration.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import Column, DateTime, String, Text, JSON, Boolean, Integer
from sqlalchemy.dialects.postgresql import JSONB, UUID, ARRAY
from sqlalchemy.sql import func

from app.core.database import Base


class AgentPersona(Base):
    """
    Agent Persona definition for the Interactive AI Agent Runtime.
    
    This table stores the complete definition of an AI agent persona,
    including its system prompt, allowed tools, and AI model configuration.
    The Generic Agent Runtime loads these personas to execute tasks.
    """
    __tablename__ = "agent_personas"

    # Primary Key
    persona_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Agent Identity
    name = Column(String(255), nullable=False, index=True)  # e.g., "Lead Financial Researcher"
    description = Column(Text, nullable=True)  # Human-readable description
    
    # AI Behavior Definition
    system_prompt = Column(Text, nullable=False)  # The core persona prompt for the AI
    """
    The system_prompt defines the agent's personality, expertise, and behavior.
    Example: "You are a world-class financial researcher with 20 years of experience 
    analyzing Fortune 500 companies. You provide thorough, data-driven analysis..."
    """
    
    # Tool Access Control
    allowed_tools = Column(ARRAY(String), nullable=False, default=list)  # e.g., ["internet_search", "data_analysis"]
    """
    List of tools this agent persona is permitted to use.
    Tools are implemented in the MCP and may include:
    - internet_search: Web search capabilities
    - data_analysis: Data processing and analysis
    - document_analysis: PDF/document processing
    - financial_data: Financial market data access
    - chart_generation: Creating charts and visualizations
    """
    
    # AI Model Configuration
    default_provider = Column(String(50), nullable=False, default="ollama")  # e.g., 'ollama', 'openai', 'anthropic'
    default_model = Column(String(100), nullable=False, default="llama3.1:latest")  # e.g., 'llama3.1:latest', 'gpt-4'
    
    # Model Parameters
    model_parameters = Column(JSONB, default=lambda: {})
    """
    AI model parameters for fine-tuning behavior:
    {
        "temperature": 0.7,
        "max_tokens": 2000,
        "top_p": 0.9,
        "frequency_penalty": 0.0,
        "presence_penalty": 0.0
    }
    """
    
    # Agent Metadata
    category = Column(String(100), nullable=True, index=True)  # e.g., "financial", "research", "writing"
    tags = Column(ARRAY(String), default=lambda: [])  # For organization and filtering
    
    # Usage Tracking
    usage_count = Column(Integer, default=0)  # How many times this persona has been used
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    
    # Configuration
    is_active = Column(Boolean, default=True, index=True)  # Whether this persona can be used
    is_system = Column(Boolean, default=False)  # Whether this is a built-in system persona
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Ownership (for multi-tenant scenarios)
    created_by = Column(String(255), nullable=True)  # User who created this persona
    
    def __init__(self, **kwargs):
        # Generate UUID if not provided
        if 'persona_id' not in kwargs:
            kwargs['persona_id'] = uuid.uuid4()
        super().__init__(**kwargs)
        if self.model_parameters is None:
            self.model_parameters = {}
        if self.tags is None:
            self.tags = []
        if self.usage_count is None:
            self.usage_count = 0
        if self.is_active is None:
            self.is_active = True
        if self.is_system is None:
            self.is_system = False
    
    def __repr__(self):
        return f"<AgentPersona(persona_id={self.persona_id}, name='{self.name}', provider='{self.default_provider}')>"


class ToolDefinition(Base):
    """
    Tool definitions available for agent personas.
    
    This table catalogs all available tools that can be assigned
    to agent personas via the allowed_tools field.
    """
    __tablename__ = "tool_definitions"

    # Primary Key
    tool_id = Column(String(100), primary_key=True)  # e.g., "internet_search"
    
    # Tool Identity
    name = Column(String(255), nullable=False)  # Human-readable name
    description = Column(Text, nullable=False)  # What this tool does
    
    # Tool Configuration
    tool_type = Column(String(50), nullable=False)  # e.g., "search", "analysis", "generation"
    implementation = Column(String(100), nullable=False)  # Which service/class implements this
    
    # Parameters Schema
    parameters_schema = Column(JSONB, default=lambda: {})
    """
    JSON Schema defining the parameters this tool accepts:
    {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query"},
            "max_results": {"type": "integer", "default": 10}
        },
        "required": ["query"]
    }
    """
    
    # Tool Metadata
    category = Column(String(100), nullable=True, index=True)
    required_credentials = Column(ARRAY(String), default=lambda: [])  # e.g., ["openai_api_key", "serp_api_key"]
    
    # Availability
    is_enabled = Column(Boolean, default=True, index=True)
    requires_approval = Column(Boolean, default=False)  # Whether tool usage needs approval
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.parameters_schema is None:
            self.parameters_schema = {}
        if self.required_credentials is None:
            self.required_credentials = []
        if self.is_enabled is None:
            self.is_enabled = True
        if self.requires_approval is None:
            self.requires_approval = False
    
    def __repr__(self):
        return f"<ToolDefinition(tool_id='{self.tool_id}', name='{self.name}', type='{self.tool_type}')>"


class AgentExecution(Base):
    """
    Execution tracking for agent persona instances.
    
    This table tracks individual executions of agent personas,
    providing audit trails and performance metrics.
    """
    __tablename__ = "agent_executions"

    # Primary Key
    execution_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # References
    persona_id = Column(UUID(as_uuid=True), nullable=False, index=True)  # Reference to AgentPersona
    task_id = Column(UUID(as_uuid=True), nullable=False, index=True)  # Reference to Task
    
    # Execution Details
    execution_step = Column(String(100), nullable=False)  # Which step in the workflow
    prompt_sent = Column(Text, nullable=True)  # The actual prompt sent to AI
    ai_response = Column(Text, nullable=True)  # The AI's response
    
    # Tool Usage
    tools_used = Column(JSONB, default=lambda: [])  # List of tools used in this execution
    tool_outputs = Column(JSONB, default=lambda: {})  # Outputs from tool executions
    
    # Model Info
    model_provider = Column(String(50), nullable=True)
    model_name = Column(String(100), nullable=True)
    model_parameters = Column(JSONB, default=lambda: {})
    
    # Performance Metrics
    processing_time_ms = Column(Integer, nullable=True)  # Total processing time
    ai_response_time_ms = Column(Integer, nullable=True)  # Time for AI to respond
    tokens_used = Column(Integer, nullable=True)  # Total tokens consumed
    
    # Status
    status = Column(String(50), nullable=False, default="pending")  # pending, running, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    def __init__(self, **kwargs):
        # Generate UUID if not provided
        if 'execution_id' not in kwargs:
            kwargs['execution_id'] = uuid.uuid4()
        super().__init__(**kwargs)
        if self.tools_used is None:
            self.tools_used = []
        if self.tool_outputs is None:
            self.tool_outputs = {}
        if self.model_parameters is None:
            self.model_parameters = {}
        if self.status is None:
            self.status = "pending"
    
    def __repr__(self):
        return f"<AgentExecution(execution_id={self.execution_id}, persona_id={self.persona_id}, status='{self.status}')>"