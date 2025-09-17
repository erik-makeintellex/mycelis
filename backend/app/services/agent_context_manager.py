"""
Agent Context Manager - MCP Document and Context Operations.

This module handles MCP document management, prompt construction, and context
operations for the Agent Runtime service. It provides specialized functionality
for managing agent persona contexts, building intelligent prompts, and
coordinating context state across agent executions.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.agent import AgentPersona
from app.models.task import TaskContext

logger = get_logger(__name__)


class AgentContextManager:
    """Manages MCP document context, prompt construction, and persona operations.

    This service handles the context management aspects of agent execution,
    including persona loading, prompt construction, and MCP document state
    management. It provides intelligent context integration and history
    management for sophisticated AI agent interactions.

    Core Responsibilities:
    1. Agent Persona database loading and configuration management
    2. Task Context retrieval and state management
    3. Intelligent prompt construction with context integration
    4. Historical context and conversation management
    5. Tool capability description and integration
    6. Context state updates and persistence coordination

    Architecture:
    - Database-backed persona and context retrieval
    - Rich prompt construction with contextual awareness
    - Tool capability integration and description management
    - Context state tracking and update coordination

    This manager enables sophisticated AI interactions by providing rich,
    contextual prompts that incorporate task history, available tools,
    and execution state for optimal agent performance.
    """

    def __init__(self):
        """Initialize the Agent Context Manager with configuration."""
        # Persona name mapping for agent type resolution
        self.persona_name_mapping = {
            "researcher": "Financial Researcher",
            "writer": "Report Writer",
            "analyst": "Senior Analyst"
        }

        # Tool descriptions for intelligent prompt construction
        self.tool_descriptions = {
            "internet_search": "searching the web for current information and research",
            "write_text_file": "writing plain text content to files in the agent workspace",
            "write_json_file": "writing structured JSON data to files with validation",
            "write_yaml_file": "writing YAML configuration files with proper formatting",
            "append_to_file": "appending new content to existing files",
            "write_database_record": "storing structured data in the database for persistence",
            "update_database_record": "updating existing database records with new information",
            "delete_database_record": "removing database records when no longer needed",
            "read_database_record": "retrieving specific database records by ID",
            "query_database_records": "searching and filtering database records with pagination",
            "search_database_records": "performing full-text search across database records",
            "data_analysis": "analyzing and processing data",
            "document_analysis": "reading and analyzing documents",
            "financial_data": "accessing financial market data",
            "chart_generation": "creating charts and visualizations"
        }

    async def load_persona_and_context(
        self,
        session: AsyncSession,
        agent_type: str,
        task_id: str
    ) -> tuple[Optional[AgentPersona], Optional[TaskContext]]:
        """Loads Agent Persona and Task Context from the database.

        This method performs database lookups to retrieve the appropriate
        Agent Persona configuration and current Task Context state,
        providing the foundation for agent execution.

        :param session: Active async database session
        :type session: AsyncSession
        :param agent_type: Type identifier for the agent to load
        :type agent_type: str
        :param task_id: Unique identifier of the task context
        :type task_id: str
        :return: Tuple of (Agent Persona, Task Context) or None if not found
        :rtype: tuple[Optional[AgentPersona], Optional[TaskContext]]
        """

        # Resolve persona name from agent type
        persona_name = self.persona_name_mapping.get(
            agent_type, agent_type.title()
        )

        # Load persona from database
        persona_result = await session.execute(
            select(AgentPersona)
            .where(AgentPersona.name.ilike(f"%{persona_name}%"))
            .where(AgentPersona.is_active == True)
            .limit(1)
        )
        persona = persona_result.scalar_one_or_none()

        # Load task context from database
        context_result = await session.execute(
            select(TaskContext)
            .where(TaskContext.task_id == uuid.UUID(task_id))
        )
        task_context = context_result.scalar_one_or_none()

        if persona:
            logger.debug(
                "persona_loaded_successfully",
                agent_type=agent_type,
                persona_name=persona.name,
                persona_id=str(persona.persona_id)
            )
        else:
            logger.warning(
                "persona_not_found",
                agent_type=agent_type,
                persona_name=persona_name
            )

        if task_context:
            logger.debug(
                "task_context_loaded_successfully",
                task_id=task_id,
                context_id=str(task_context.context_id)
            )
        else:
            logger.warning(
                "task_context_not_found",
                task_id=task_id
            )

        return persona, task_context

    async def construct_agent_prompt(
        self,
        persona: AgentPersona,
        context: Dict[str, Any]
    ) -> str:
        """Constructs comprehensive, context-aware prompts for AI model interaction.

        This method builds sophisticated prompts by combining the Agent Persona's
        system prompt with rich contextual information including task history,
        tool outputs, intermediate results, and available capabilities.
        The resulting prompts enable intelligent, context-aware AI responses.

        Prompt Components:
        - Agent Persona system prompt (personality and expertise)
        - Current task context and user requirements
        - Execution state and workflow position
        - Historical agent communications and results
        - Available tool outputs and intermediate data
        - Tool capability descriptions and usage instructions
        - Structured response format requirements

        :param persona: Agent Persona with system prompt and capabilities
        :type persona: AgentPersona
        :param context: Rich task context with history and state
        :type context: Dict[str, Any]
        :return: Comprehensive prompt for AI model interaction
        :rtype: str
        """

        # Extract relevant information from context
        task_metadata = context.get("task_metadata", {})
        user_request = task_metadata.get("user_request", "")
        execution_state = context.get("execution_state", {})
        agent_messages = context.get("agent_messages", [])
        tool_outputs = context.get("tool_outputs", {})
        intermediate_results = context.get("intermediate_results", {})

        # Build the comprehensive prompt
        prompt_parts = [
            # System prompt (agent's personality and expertise)
            f"SYSTEM: {persona.system_prompt}",
            "",
            # Current task context
            f"CURRENT TASK: {user_request}",
            "",
            # Execution state
            f"EXECUTION STATE:",
            f"- Current step: {execution_state.get('current_step', 'unknown')}",
            f"- Completion status: {execution_state.get('completion_status', 'pending')}",
            "",
        ]

        # Add previous agent messages if available
        if agent_messages:
            prompt_parts.extend([
                "PREVIOUS AGENT COMMUNICATIONS:",
                *[f"- {msg.get('from', 'unknown')} to {msg.get('to', 'unknown')}: {msg.get('content', '')}"
                  for msg in agent_messages[-5:]],  # Last 5 messages
                ""
            ])

        # Add tool outputs if available
        if tool_outputs:
            prompt_parts.extend([
                "AVAILABLE DATA FROM TOOLS:",
                *[f"- {tool}: {str(output)[:500]}..." if len(str(output)) > 500 else f"- {tool}: {output}"
                  for tool, output in tool_outputs.items()],
                ""
            ])

        # Add intermediate results if available
        if intermediate_results:
            prompt_parts.extend([
                "INTERMEDIATE RESULTS:",
                *[f"- {key}: {str(value)[:300]}..." if len(str(value)) > 300 else f"- {key}: {value}"
                  for key, value in intermediate_results.items()],
                ""
            ])

        # Add available tools
        if persona.allowed_tools:
            prompt_parts.extend([
                "AVAILABLE TOOLS:",
                "You can request to use any of these tools by responding with JSON in this format:",
                '{"tool_request": {"tool": "tool_name", "parameters": {"param": "value"}}}',
                "",
                "Available tools:",
                *[f"- {tool}: Use this for {self.get_tool_description(tool)}"
                  for tool in persona.allowed_tools],
                ""
            ])

        # Final instructions
        prompt_parts.extend([
            "INSTRUCTIONS:",
            "1. Analyze the current situation and determine what needs to be done",
            "2. If you need to use a tool, respond with a tool_request JSON object",
            "3. If you can provide final output, respond with your conclusion/analysis",
            "4. Be thorough and professional in your response",
            "5. Build upon previous work and avoid unnecessary repetition",
            "",
            "YOUR RESPONSE:"
        ])

        prompt = "\n".join(prompt_parts)

        logger.debug(
            "agent_prompt_constructed",
            persona_name=persona.name,
            prompt_length=len(prompt),
            has_agent_messages=bool(agent_messages),
            has_tool_outputs=bool(tool_outputs),
            has_intermediate_results=bool(intermediate_results),
            available_tools_count=len(persona.allowed_tools) if persona.allowed_tools else 0
        )

        return prompt

    def get_tool_description(self, tool_name: str) -> str:
        """Provides human-readable descriptions for available tools.

        This method returns descriptive text for tools to help AI models
        understand when and how to use each tool effectively.

        :param tool_name: Name of the tool to describe
        :type tool_name: str
        :return: Human-readable description of the tool's purpose
        :rtype: str
        """
        return self.tool_descriptions.get(
            tool_name, "performing specialized tasks"
        )

    def add_agent_message_to_context(
        self,
        context: Dict[str, Any],
        from_agent: str,
        content: str,
        message_type: str = "final_output"
    ) -> Dict[str, Any]:
        """Adds agent message to context with proper formatting and timestamps.

        This method adds structured agent communication messages to the
        context, maintaining conversation history and enabling context-aware
        interactions between agents in multi-agent workflows.

        :param context: Current task context
        :type context: Dict[str, Any]
        :param from_agent: Name of the agent sending the message
        :type from_agent: str
        :param content: Message content from the agent
        :type content: str
        :param message_type: Type of message for categorization
        :type message_type: str
        :return: Updated context with new agent message
        :rtype: Dict[str, Any]
        """
        context["agent_messages"] = context.get("agent_messages", [])
        context["agent_messages"].append({
            "from": from_agent,
            "to": "next_agent",
            "timestamp": datetime.utcnow().isoformat(),
            "content": content,
            "type": message_type
        })

        logger.debug(
            "agent_message_added_to_context",
            from_agent=from_agent,
            message_type=message_type,
            content_length=len(content),
            total_messages=len(context["agent_messages"])
        )

        return context

    def update_execution_state(
        self,
        context: Dict[str, Any],
        last_agent: str,
        current_step: Optional[str] = None,
        completion_status: Optional[str] = None
    ) -> Dict[str, Any]:
        """Updates execution state tracking in context.

        This method maintains execution state information including agent
        progression, current workflow step, and completion status for
        proper workflow coordination and monitoring.

        :param context: Current task context
        :type context: Dict[str, Any]
        :param last_agent: Name of the last agent to process
        :type last_agent: str
        :param current_step: Current step identifier (optional)
        :type current_step: Optional[str]
        :param completion_status: Updated completion status (optional)
        :type completion_status: Optional[str]
        :return: Updated context with execution state changes
        :rtype: Dict[str, Any]
        """
        if "execution_state" not in context:
            context["execution_state"] = {}

        context["execution_state"]["last_agent"] = last_agent

        if current_step is None:
            current_step = f"{last_agent.lower().replace(' ', '_')}_completed"
        context["execution_state"]["current_step"] = current_step

        if completion_status:
            context["execution_state"]["completion_status"] = completion_status

        logger.debug(
            "execution_state_updated",
            last_agent=last_agent,
            current_step=current_step,
            completion_status=completion_status
        )

        return context

    def add_error_to_context(
        self,
        context: Dict[str, Any],
        agent_name: str,
        error_message: str,
        error_type: str,
        tool_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Adds error information to context with proper structure and logging.

        This method records error information in the context for debugging,
        monitoring, and error recovery, maintaining a complete audit trail
        of execution issues and their context.

        :param context: Current task context
        :type context: Dict[str, Any]
        :param agent_name: Name of the agent where error occurred
        :type agent_name: str
        :param error_message: Description of the error
        :type error_message: str
        :param error_type: Type/category of error
        :type error_type: str
        :param tool_name: Name of tool if error occurred during tool execution
        :type tool_name: Optional[str]
        :return: Updated context with error information
        :rtype: Dict[str, Any]
        """
        context["error_log"] = context.get("error_log", [])

        error_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent": agent_name,
            "error": error_message,
            "error_type": error_type
        }

        if tool_name:
            error_entry["tool"] = tool_name

        context["error_log"].append(error_entry)

        logger.error(
            "error_added_to_context",
            agent_name=agent_name,
            error_message=error_message,
            error_type=error_type,
            tool_name=tool_name,
            total_errors=len(context["error_log"])
        )

        return context


# Global context manager instance
agent_context_manager = AgentContextManager()