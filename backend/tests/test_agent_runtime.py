"""Unit tests for Agent Runtime service."""

import asyncio
import json
import uuid
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any

import pytest
import nats

from app.services.agent_runtime import AgentRuntime
from app.models.agent import AgentPersona, AgentExecution
from app.models.task import TaskContext


class TestAgentRuntime:
    """Test cases for AgentRuntime service."""
    
    @pytest.fixture
    def runtime(self):
        """Create an AgentRuntime instance for testing."""
        return AgentRuntime()
    
    @pytest.fixture
    def sample_persona(self) -> AgentPersona:
        """Sample agent persona for testing."""
        return AgentPersona(
            persona_id=uuid.uuid4(),
            name="Test Financial Researcher",
            system_prompt="You are a financial researcher specialized in equity analysis.",
            allowed_tools=["internet_search", "data_analysis"],
            default_provider="ollama",
            default_model="llama3.1:latest",
            model_parameters={"temperature": 0.7, "max_tokens": 2000},
            is_active=True
        )
    
    @pytest.fixture
    def sample_context(self) -> Dict[str, Any]:
        """Sample task context for testing."""
        return {
            "task_metadata": {
                "user_request": "Analyze NVIDIA's latest financial performance",
                "company_name": "NVIDIA Corporation"
            },
            "execution_state": {
                "current_step": "research_phase",
                "completion_status": "pending",
                "agent_sequence": ["researcher", "analyst", "writer"]
            },
            "agent_messages": [],
            "tool_outputs": {},
            "intermediate_results": {}
        }
    
    @pytest.mark.asyncio
    async def test_runtime_initialization(self, runtime):
        """Test AgentRuntime initialization."""
        assert runtime.nc is None
        assert runtime.js is None
        assert runtime.running is False
        assert runtime.active_executions == {}
        assert runtime.agent_process_subject == "task.agent.*.process"
    
    @pytest.mark.asyncio
    async def test_construct_agent_prompt(self, runtime, sample_persona, sample_context):
        """Test prompt construction for AI models."""
        prompt = await runtime._construct_agent_prompt(sample_persona, sample_context)
        
        # Check that prompt contains key components
        assert "SYSTEM: You are a financial researcher" in prompt
        assert "CURRENT TASK: Analyze NVIDIA's latest financial performance" in prompt
        assert "EXECUTION STATE:" in prompt
        assert "research_phase" in prompt
        assert "AVAILABLE TOOLS:" in prompt
        assert "internet_search" in prompt
        assert "data_analysis" in prompt
        assert "YOUR RESPONSE:" in prompt
    
    @pytest.mark.asyncio
    async def test_construct_prompt_with_history(self, runtime, sample_persona, sample_context):
        """Test prompt construction with conversation history."""
        # Add some agent messages to context
        sample_context["agent_messages"] = [
            {
                "from": "previous_agent",
                "to": "current_agent", 
                "content": "Initial research completed",
                "timestamp": datetime.utcnow().isoformat()
            }
        ]
        
        # Add some tool outputs
        sample_context["tool_outputs"] = {
            "internet_search": "NVIDIA reported Q3 earnings of $18.1B revenue"
        }
        
        prompt = await runtime._construct_agent_prompt(sample_persona, sample_context)
        
        assert "PREVIOUS AGENT COMMUNICATIONS:" in prompt
        assert "Initial research completed" in prompt
        assert "AVAILABLE DATA FROM TOOLS:" in prompt
        assert "NVIDIA reported Q3 earnings" in prompt
    
    @pytest.mark.asyncio
    async def test_extract_tool_request_valid_json(self, runtime):
        """Test extracting valid tool requests from AI responses."""
        ai_response = '''
        I need to search for more information about NVIDIA.
        {"tool_request": {"tool": "internet_search", "parameters": {"query": "NVIDIA Q3 2024 earnings"}}}
        This will help me get the latest data.
        '''
        
        tool_request = runtime._extract_tool_request(ai_response)
        
        assert tool_request is not None
        assert tool_request["tool"] == "internet_search"
        assert tool_request["parameters"]["query"] == "NVIDIA Q3 2024 earnings"
    
    @pytest.mark.asyncio
    async def test_extract_tool_request_no_json(self, runtime):
        """Test handling AI responses without tool requests."""
        ai_response = '''
        Based on my analysis of NVIDIA's financial performance,
        the company has shown strong growth in the AI sector.
        Revenue increased by 206% year-over-year.
        '''
        
        tool_request = runtime._extract_tool_request(ai_response)
        assert tool_request is None
    
    @pytest.mark.asyncio
    async def test_extract_tool_request_invalid_json(self, runtime):
        """Test handling malformed JSON in AI responses."""
        ai_response = '''
        {"tool_request": {"tool": "internet_search", "parameters": {"query": "NVIDIA"
        '''
        
        tool_request = runtime._extract_tool_request(ai_response)
        assert tool_request is None
    
    @pytest.mark.asyncio
    async def test_get_tool_description(self, runtime):
        """Test tool description retrieval."""
        assert runtime._get_tool_description("internet_search") == "searching the web for current information"
        assert runtime._get_tool_description("data_analysis") == "analyzing and processing data"
        assert runtime._get_tool_description("unknown_tool") == "performing specialized tasks"
    
    @pytest.mark.asyncio
    @patch('app.services.agent_runtime.get_session')
    async def test_load_persona_and_context(self, mock_get_session, runtime):
        """Test loading persona and context from database."""
        # Mock database session and results
        mock_session = AsyncMock()
        mock_get_session.return_value.__aenter__.return_value = mock_session
        
        # Mock persona query result
        mock_persona_result = MagicMock()
        mock_persona_result.scalar_one_or_none.return_value = AgentPersona(
            name="Financial Researcher",
            system_prompt="Test prompt",
            allowed_tools=["internet_search"],
            default_provider="ollama",
            default_model="llama3.1"
        )
        
        # Mock context query result  
        mock_context_result = MagicMock()
        mock_context_result.scalar_one_or_none.return_value = TaskContext(
            task_id=uuid.uuid4(),
            context_data={"test": "data"}
        )
        
        mock_session.execute.side_effect = [mock_persona_result, mock_context_result]
        
        persona, context = await runtime._load_persona_and_context(
            mock_session, "researcher", str(uuid.uuid4())
        )
        
        assert persona is not None
        assert persona.name == "Financial Researcher"
        assert context is not None
        assert context.context_data == {"test": "data"}
    
    @pytest.mark.asyncio
    @patch('app.services.agent_runtime.tool_executor')
    async def test_execute_tool_request_authorized(self, mock_tool_executor, runtime, sample_persona):
        """Test executing authorized tool requests."""
        mock_tool_executor.execute_tool = AsyncMock(return_value="Search results for NVIDIA")
        
        context = {"tool_outputs": {}}
        tool_request = {
            "tool": "internet_search",
            "parameters": {"query": "NVIDIA earnings"}
        }
        
        execution_id = str(uuid.uuid4())
        runtime.active_executions[execution_id] = AgentExecution(
            execution_id=uuid.UUID(execution_id),
            persona_id=sample_persona.persona_id,
            task_id=uuid.uuid4(),
            execution_step="test"
        )
        
        updated_context = await runtime._execute_tool_request(
            execution_id, sample_persona, context, tool_request
        )
        
        # Verify tool was executed
        mock_tool_executor.execute_tool.assert_called_once_with(
            "internet_search", {"query": "NVIDIA earnings"}
        )
        
        # Verify context was updated
        assert "tool_outputs" in updated_context
        assert len(updated_context["tool_outputs"]) > 0
        
        # Verify execution tracking was updated
        execution = runtime.active_executions[execution_id]
        assert len(execution.tools_used) == 1
        assert execution.tools_used[0]["tool"] == "internet_search"
    
    @pytest.mark.asyncio
    async def test_execute_tool_request_unauthorized(self, runtime, sample_persona):
        """Test rejecting unauthorized tool requests."""
        context = {"tool_outputs": {}}
        tool_request = {
            "tool": "unauthorized_tool",
            "parameters": {"query": "test"}
        }
        
        execution_id = str(uuid.uuid4())
        
        with pytest.raises(ValueError, match="not authorized to use tool"):
            await runtime._execute_tool_request(
                execution_id, sample_persona, context, tool_request
            )


class TestAgentRuntimeIntegration:
    """Integration tests for AgentRuntime with mocked dependencies."""
    
    @pytest.fixture
    def runtime(self):
        """Create an AgentRuntime instance for integration testing."""
        return AgentRuntime()
    
    @pytest.mark.asyncio
    @patch('app.services.agent_runtime.ai_provider_manager')
    @patch('app.services.agent_runtime.tool_executor')
    @patch('app.services.agent_runtime.event_publisher')
    async def test_thought_process_execution_final_output(
        self, mock_event_publisher, mock_tool_executor, mock_ai_provider, runtime
    ):
        """Test complete thought process execution with final output."""
        # Mock AI provider response (no tool request)
        mock_ai_provider.generate_response = AsyncMock(return_value='''
        Based on my analysis, NVIDIA has demonstrated exceptional growth
        in the AI and data center markets, with Q3 2024 revenue reaching $18.1B.
        ''')
        
        persona = AgentPersona(
            name="Test Researcher",
            system_prompt="You are a researcher",
            allowed_tools=["internet_search"],
            default_provider="ollama",
            default_model="llama3.1"
        )
        
        context = {
            "task_metadata": {"user_request": "Analyze NVIDIA"},
            "execution_state": {"current_step": "research"},
            "agent_messages": []
        }
        
        execution_id = str(uuid.uuid4())
        runtime.active_executions[execution_id] = AgentExecution(
            execution_id=uuid.UUID(execution_id),
            persona_id=uuid.uuid4(),
            task_id=uuid.uuid4(),
            execution_step="test"
        )
        
        updated_context = await runtime._execute_thought_process(
            execution_id, persona, context
        )
        
        # Verify AI was called
        mock_ai_provider.generate_response.assert_called_once()
        
        # Verify context was updated with agent message
        assert "agent_messages" in updated_context
        assert len(updated_context["agent_messages"]) == 1
        assert "NVIDIA has demonstrated exceptional growth" in updated_context["agent_messages"][0]["content"]
        assert updated_context["agent_messages"][0]["type"] == "final_output"
    
    @pytest.mark.asyncio
    @patch('app.services.agent_runtime.ai_provider_manager')
    @patch('app.services.agent_runtime.tool_executor')
    async def test_thought_process_with_tool_execution(
        self, mock_tool_executor, mock_ai_provider, runtime
    ):
        """Test thought process with tool execution and continuation."""
        # First AI response requests a tool
        # Second AI response provides final output
        mock_ai_provider.generate_response = AsyncMock(side_effect=[
            '{"tool_request": {"tool": "internet_search", "parameters": {"query": "NVIDIA earnings"}}}',
            'Based on the search results, NVIDIA is performing well.'
        ])
        
        # Mock tool execution
        mock_tool_executor.execute_tool = AsyncMock(return_value="NVIDIA Q3 earnings: $18.1B revenue")
        
        persona = AgentPersona(
            name="Test Researcher",
            system_prompt="You are a researcher",
            allowed_tools=["internet_search"],
            default_provider="ollama",
            default_model="llama3.1"
        )
        
        context = {
            "task_metadata": {"user_request": "Analyze NVIDIA"},
            "execution_state": {"current_step": "research"},
            "agent_messages": [],
            "tool_outputs": {}
        }
        
        execution_id = str(uuid.uuid4())
        runtime.active_executions[execution_id] = AgentExecution(
            execution_id=uuid.UUID(execution_id),
            persona_id=uuid.uuid4(),
            task_id=uuid.uuid4(),
            execution_step="test"
        )
        
        updated_context = await runtime._execute_thought_process(
            execution_id, persona, context
        )
        
        # Verify AI was called twice (tool request + continuation)
        assert mock_ai_provider.generate_response.call_count == 2
        
        # Verify tool was executed
        mock_tool_executor.execute_tool.assert_called_once_with(
            "internet_search", {"query": "NVIDIA earnings"}
        )
        
        # Verify context contains both tool output and final message
        assert "tool_outputs" in updated_context
        assert len(updated_context["tool_outputs"]) > 0
        assert "agent_messages" in updated_context
        assert len(updated_context["agent_messages"]) == 1
        assert updated_context["agent_messages"][0]["type"] == "final_output_with_tools"