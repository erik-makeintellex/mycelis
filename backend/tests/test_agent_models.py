"""Unit tests for Agent Persona models and related functionality."""

import uuid
from datetime import datetime
from typing import Dict, Any

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import AgentPersona, ToolDefinition, AgentExecution
from app.core.database import get_session


class TestAgentPersona:
    """Test cases for AgentPersona model."""
    
    @pytest.fixture
    def sample_persona_data(self) -> Dict[str, Any]:
        """Sample data for creating agent personas."""
        return {
            "name": "Test Financial Researcher",
            "description": "A test agent for financial research",
            "system_prompt": "You are a world-class financial researcher...",
            "allowed_tools": ["internet_search", "data_analysis"],
            "default_provider": "ollama",
            "default_model": "llama3.1:latest",
            "model_parameters": {"temperature": 0.7, "max_tokens": 2000},
            "category": "financial",
            "tags": ["research", "finance"],
            "is_active": True,
            "is_system": False,
            "created_by": "test_user"
        }
    
    @pytest.mark.asyncio
    async def test_create_agent_persona(self, sample_persona_data):
        """Test creating a new agent persona."""
        persona = AgentPersona(**sample_persona_data)
        
        assert persona.name == "Test Financial Researcher"
        assert persona.system_prompt == "You are a world-class financial researcher..."
        assert persona.allowed_tools == ["internet_search", "data_analysis"]
        assert persona.default_provider == "ollama"
        assert persona.default_model == "llama3.1:latest"
        assert persona.is_active is True
        assert persona.usage_count == 0
        
        # UUID should be auto-generated
        assert persona.persona_id is not None
        assert isinstance(persona.persona_id, uuid.UUID)
    
    @pytest.mark.asyncio
    async def test_agent_persona_defaults(self):
        """Test default values for agent persona."""
        persona = AgentPersona(
            name="Minimal Agent",
            system_prompt="Basic prompt",
            allowed_tools=[],
            default_provider="ollama",
            default_model="llama3.1:latest"
        )
        
        assert persona.allowed_tools == []
        assert persona.model_parameters == {}
        assert persona.tags == []
        assert persona.usage_count == 0
        assert persona.is_active is True
        assert persona.is_system is False
    
    @pytest.mark.asyncio 
    async def test_agent_persona_repr(self, sample_persona_data):
        """Test string representation of agent persona."""
        persona = AgentPersona(**sample_persona_data)
        repr_str = repr(persona)
        
        assert "AgentPersona" in repr_str
        assert "Test Financial Researcher" in repr_str
        assert "ollama" in repr_str


class TestToolDefinition:
    """Test cases for ToolDefinition model."""
    
    @pytest.fixture
    def sample_tool_data(self) -> Dict[str, Any]:
        """Sample data for creating tool definitions."""
        return {
            "tool_id": "internet_search",
            "name": "Internet Search",
            "description": "Search the internet for information",
            "tool_type": "search",
            "implementation": "SearchService",
            "parameters_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer", "default": 10}
                },
                "required": ["query"]
            },
            "category": "research",
            "required_credentials": ["search_api_key"],
            "is_enabled": True,
            "requires_approval": False
        }
    
    @pytest.mark.asyncio
    async def test_create_tool_definition(self, sample_tool_data):
        """Test creating a new tool definition."""
        tool = ToolDefinition(**sample_tool_data)
        
        assert tool.tool_id == "internet_search"
        assert tool.name == "Internet Search"
        assert tool.tool_type == "search"
        assert tool.implementation == "SearchService"
        assert tool.is_enabled is True
        assert tool.requires_approval is False
        assert "query" in tool.parameters_schema["properties"]
    
    @pytest.mark.asyncio
    async def test_tool_definition_defaults(self):
        """Test default values for tool definition."""
        tool = ToolDefinition(
            tool_id="test_tool",
            name="Test Tool",
            description="A test tool",
            tool_type="utility",
            implementation="TestService"
        )
        
        assert tool.parameters_schema == {}
        assert tool.required_credentials == []
        assert tool.is_enabled is True
        assert tool.requires_approval is False
    
    @pytest.mark.asyncio
    async def test_tool_definition_repr(self, sample_tool_data):
        """Test string representation of tool definition."""
        tool = ToolDefinition(**sample_tool_data)
        repr_str = repr(tool)
        
        assert "ToolDefinition" in repr_str
        assert "internet_search" in repr_str
        assert "Internet Search" in repr_str
        assert "search" in repr_str


class TestAgentExecution:
    """Test cases for AgentExecution model."""
    
    @pytest.fixture
    def sample_execution_data(self) -> Dict[str, Any]:
        """Sample data for creating agent executions."""
        return {
            "persona_id": uuid.uuid4(),
            "task_id": uuid.uuid4(),
            "execution_step": "research_phase",
            "prompt_sent": "Analyze the financial data for NVDA...",
            "ai_response": "Based on the analysis...",
            "tools_used": [
                {"tool": "internet_search", "parameters": {"query": "NVDA earnings"}}
            ],
            "tool_outputs": {"internet_search": "Search results..."},
            "model_provider": "ollama",
            "model_name": "llama3.1:latest",
            "model_parameters": {"temperature": 0.7},
            "processing_time_ms": 5000,
            "ai_response_time_ms": 3000,
            "tokens_used": 1500,
            "status": "completed"
        }
    
    @pytest.mark.asyncio
    async def test_create_agent_execution(self, sample_execution_data):
        """Test creating a new agent execution."""
        execution = AgentExecution(**sample_execution_data)
        
        assert execution.execution_step == "research_phase"
        assert execution.model_provider == "ollama"
        assert execution.model_name == "llama3.1:latest"
        assert execution.status == "completed"
        assert execution.processing_time_ms == 5000
        assert execution.tokens_used == 1500
        
        # Execution ID should be auto-generated
        assert execution.execution_id is not None
        assert isinstance(execution.execution_id, uuid.UUID)
    
    @pytest.mark.asyncio
    async def test_agent_execution_defaults(self):
        """Test default values for agent execution."""
        execution = AgentExecution(
            persona_id=uuid.uuid4(),
            task_id=uuid.uuid4(),
            execution_step="test_step"
        )
        
        assert execution.status == "pending"
        assert execution.tools_used == []
        assert execution.tool_outputs == {}
        assert execution.model_parameters == {}
    
    @pytest.mark.asyncio
    async def test_agent_execution_repr(self, sample_execution_data):
        """Test string representation of agent execution."""
        execution = AgentExecution(**sample_execution_data)
        repr_str = repr(execution)
        
        assert "AgentExecution" in repr_str
        assert "completed" in repr_str


class TestAgentModelsIntegration:
    """Integration tests for agent models working together."""
    
    @pytest.mark.asyncio
    async def test_persona_execution_relationship(self):
        """Test the relationship between personas and executions."""
        # This would test foreign key relationships in a real database
        persona_id = uuid.uuid4()
        task_id = uuid.uuid4()
        
        persona = AgentPersona(
            persona_id=persona_id,
            name="Test Agent",
            system_prompt="Test prompt",
            allowed_tools=["test_tool"],
            default_provider="ollama",
            default_model="test_model"
        )
        
        execution = AgentExecution(
            persona_id=persona_id,
            task_id=task_id,
            execution_step="test_step",
            status="running"
        )
        
        assert execution.persona_id == persona.persona_id
        assert execution.task_id == task_id
    
    @pytest.mark.asyncio
    async def test_tool_persona_compatibility(self):
        """Test that tools and personas work together correctly."""
        persona = AgentPersona(
            name="Research Agent",
            system_prompt="Research prompt",
            allowed_tools=["internet_search", "data_analysis"],
            default_provider="ollama", 
            default_model="llama3.1"
        )
        
        tool = ToolDefinition(
            tool_id="internet_search",
            name="Internet Search",
            description="Search tool",
            tool_type="search",
            implementation="SearchService"
        )
        
        # Check that persona can use this tool
        assert tool.tool_id in persona.allowed_tools