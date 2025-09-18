"""
Pydantic schemas for Agent Personas API.

These schemas define the request/response models for the Agent Personas REST API,
providing validation and serialization for all agent-related operations.
"""

import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field, validator


class CreateAgentPersonaRequest(BaseModel):
    """Request schema for creating a new agent persona."""
    
    name: str = Field(..., min_length=1, max_length=255, description="Human-readable name for the persona")
    description: Optional[str] = Field(None, description="Detailed description of the persona's purpose")
    system_prompt: str = Field(..., min_length=10, description="AI system prompt defining the persona's behavior")
    allowed_tools: List[str] = Field(default_factory=list, description="List of tools this persona can use")
    default_provider: str = Field(default="ollama", description="Default AI provider for this persona")
    default_model: str = Field(default="llama3.1:latest", description="Default AI model name")
    model_parameters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="AI model parameters")
    category: Optional[str] = Field(None, description="Persona category for organization")
    tags: Optional[List[str]] = Field(default_factory=list, description="Tags for filtering and organization")
    
    @validator('default_provider')
    def validate_provider(cls, v):
        allowed_providers = ['ollama', 'openai', 'anthropic']
        if v not in allowed_providers:
            raise ValueError(f'Provider must be one of: {", ".join(allowed_providers)}')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        if v is None:
            return v
        allowed_categories = ['financial', 'research', 'writing', 'analysis', 'creative', 'technical']
        if v not in allowed_categories:
            raise ValueError(f'Category must be one of: {", ".join(allowed_categories)}')
        return v
    
    @validator('allowed_tools')
    def validate_tools(cls, v):
        if not isinstance(v, list):
            raise ValueError('allowed_tools must be a list')
        # Check for duplicates
        if len(v) != len(set(v)):
            raise ValueError('allowed_tools cannot contain duplicates')
        return v


class UpdateAgentPersonaRequest(BaseModel):
    """Request schema for updating an agent persona."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    system_prompt: Optional[str] = Field(None, min_length=10)
    allowed_tools: Optional[List[str]] = None
    default_provider: Optional[str] = None
    default_model: Optional[str] = None
    model_parameters: Optional[Dict[str, Any]] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_active: Optional[bool] = None
    
    @validator('default_provider')
    def validate_provider(cls, v):
        if v is None:
            return v
        allowed_providers = ['ollama', 'openai', 'anthropic']
        if v not in allowed_providers:
            raise ValueError(f'Provider must be one of: {", ".join(allowed_providers)}')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        if v is None:
            return v
        allowed_categories = ['financial', 'research', 'writing', 'analysis', 'creative', 'technical']
        if v not in allowed_categories:
            raise ValueError(f'Category must be one of: {", ".join(allowed_categories)}')
        return v
    
    @validator('allowed_tools')
    def validate_tools(cls, v):
        if v is None:
            return v
        if not isinstance(v, list):
            raise ValueError('allowed_tools must be a list')
        if len(v) != len(set(v)):
            raise ValueError('allowed_tools cannot contain duplicates')
        return v


class AgentPersonaResponse(BaseModel):
    """Response schema for agent persona data."""
    
    persona_id: uuid.UUID
    name: str
    description: Optional[str]
    system_prompt: str
    allowed_tools: List[str]
    default_provider: str
    default_model: str
    model_parameters: Dict[str, Any]
    category: Optional[str]
    tags: List[str]
    usage_count: int
    last_used_at: Optional[datetime]
    is_active: bool
    is_system: bool
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str]
    
    class Config:
        from_attributes = True


class AgentPersonaListResponse(BaseModel):
    """Response schema for paginated list of agent personas."""

    personas: List[AgentPersonaResponse]
    total: int
    limit: int
    offset: int
    has_more: bool


class BasePersonaTemplateResponse(BaseModel):
    """Response schema for base persona template."""

    name: str = Field(default="", description="Template name (empty for user to fill)")
    description: str = Field(default="", description="Template description (empty for user to fill)")
    system_prompt: str = Field(..., description="Pre-structured XML system prompt with communication protocol")
    allowed_tools: List[str] = Field(default_factory=list, description="Default empty tools list")
    default_provider: str = Field(default="ollama", description="Default AI provider")
    default_model: str = Field(default="llama3.1:latest", description="Default AI model")
    model_parameters: Dict[str, Any] = Field(default_factory=dict, description="Default model parameters")
    category: Optional[str] = Field(default=None, description="Template category (empty for user selection)")
    tags: List[str] = Field(default_factory=list, description="Default empty tags list")


class CreateToolDefinitionRequest(BaseModel):
    """Request schema for creating a new tool definition."""
    
    tool_id: str = Field(..., pattern=r'^[a-z0-9_]+$', max_length=100, description="Unique tool identifier")
    name: str = Field(..., max_length=255, description="Human-readable tool name")
    description: str = Field(..., description="What this tool does")
    tool_type: str = Field(..., max_length=50, description="Category of tool functionality")
    implementation: str = Field(..., max_length=100, description="Service/class that implements this tool")
    parameters_schema: Optional[Dict[str, Any]] = Field(default_factory=dict, description="JSON Schema for tool parameters")
    category: Optional[str] = Field(None, description="Tool category for organization")
    required_credentials: Optional[List[str]] = Field(default_factory=list, description="Credentials needed to use this tool")
    requires_approval: bool = Field(default=False, description="Whether tool usage requires approval")


class ToolDefinitionResponse(BaseModel):
    """Response schema for tool definition data."""
    
    tool_id: str
    name: str
    description: str
    tool_type: str
    implementation: str
    parameters_schema: Dict[str, Any]
    category: Optional[str]
    required_credentials: List[str]
    is_enabled: bool
    requires_approval: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ToolDefinitionListResponse(BaseModel):
    """Response schema for list of tool definitions."""
    
    tools: List[ToolDefinitionResponse]


class AgentExecutionResponse(BaseModel):
    """Response schema for agent execution data."""
    
    execution_id: uuid.UUID
    persona_id: uuid.UUID
    task_id: uuid.UUID
    execution_step: str
    model_provider: Optional[str]
    model_name: Optional[str]
    processing_time_ms: Optional[int]
    ai_response_time_ms: Optional[int]
    tokens_used: Optional[int]
    tools_used: List[Dict[str, Any]]
    status: str
    error_message: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PersonaPerformanceSummary(BaseModel):
    """Performance summary for a persona."""
    
    total_executions: int
    successful_executions: int
    failed_executions: int
    success_rate: float = Field(..., ge=0.0, le=1.0)
    average_processing_time_ms: Optional[float]
    average_tokens_used: Optional[float]
    most_used_tools: List[Dict[str, Any]]
    date_range: Dict[str, datetime]


class PersonaExecutionHistoryResponse(BaseModel):
    """Response schema for persona execution history."""
    
    executions: List[AgentExecutionResponse]
    total: int
    performance_summary: PersonaPerformanceSummary


class ErrorResponse(BaseModel):
    """Standard error response schema."""
    
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime
    
    @classmethod
    def create(cls, error_code: str, message: str, details: Optional[Dict[str, Any]] = None):
        return cls(
            error=error_code,
            message=message,
            details=details,
            timestamp=datetime.utcnow()
        )