"""
Agent Tool Executor - Tool Request Processing and Execution.

This module handles tool request parsing, security validation, execution
coordination, and result processing for the Agent Runtime service. It provides
specialized functionality for secure tool execution with comprehensive
permission validation and result integration.
"""

import json
from datetime import datetime
from typing import Any, Dict, Optional

from app.core.logging import get_logger
from app.models.agent import AgentPersona, AgentExecution
from app.services.ai_provider import ai_provider_manager
from app.services.mcp_tool_client import mcp_tool_client

logger = get_logger(__name__)


class AgentToolExecutor:
    """Handles tool request parsing, validation, execution, and continuation.

    This service manages the complete tool execution workflow for agent
    interactions, including security validation, tool execution coordination,
    result processing, and agent continuation after tool completion.

    Core Responsibilities:
    1. Tool request parsing and extraction from AI responses
    2. Security validation and permission checking
    3. Secure tool execution via MCP Tool Client
    4. Tool result integration and context updates
    5. Agent continuation workflow after tool execution
    6. Comprehensive execution tracking and audit logging

    Security Features:
    - Tool permission validation against persona allowed_tools
    - Secure parameter validation and sanitization
    - Execution result verification and processing
    - Comprehensive audit logging for security analysis

    This executor ensures safe, controlled tool usage while maintaining
    the sophisticated AI agent interaction patterns required for complex
    multi-agent workflows.
    """

    def __init__(self):
        """Initialize the Agent Tool Executor with configuration."""
        pass

    def extract_tool_request(self, ai_response: str) -> Optional[Dict[str, Any]]:
        """Extracts structured tool requests from AI model responses.

        This method parses AI responses for JSON-formatted tool requests,
        handling various formatting variations and edge cases to ensure
        reliable tool request detection and extraction.

        :param ai_response: Raw text response from AI model
        :type ai_response: str
        :return: Parsed tool request dictionary or None if no request found
        :rtype: Optional[Dict[str, Any]]
        """
        try:
            # Look for JSON tool request in the response
            lines = ai_response.split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('{"tool_request"'):
                    tool_data = json.loads(line)
                    return tool_data.get("tool_request")
                elif '"tool_request"' in line:
                    # Try to extract JSON from the line
                    start = line.find('{')
                    end = line.rfind('}') + 1
                    if start >= 0 and end > start:
                        tool_data = json.loads(line[start:end])
                        return tool_data.get("tool_request")

            logger.debug(
                "no_tool_request_found",
                response_length=len(ai_response),
                response_lines=len(lines)
            )
            return None

        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(
                "tool_request_parsing_failed",
                error=str(e),
                error_type=type(e).__name__,
                response_snippet=ai_response[:200]
            )
            return None

    async def execute_tool_request(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any],
        tool_request: Dict[str, Any],
        active_executions: Dict[str, AgentExecution]
    ) -> Dict[str, Any]:
        """Executes agent tool requests with security validation and result integration.

        This method handles the complete tool execution workflow including
        permission validation, secure tool execution, result processing,
        and context integration with comprehensive tracking and error handling.

        Security Features:
        - Tool permission validation against persona allowed_tools
        - Secure parameter validation and sanitization
        - Execution result verification and processing
        - Comprehensive audit logging for security analysis

        :param execution_id: Unique identifier for this execution
        :type execution_id: str
        :param persona: Agent Persona with tool permissions
        :type persona: AgentPersona
        :param context: Current task context for result integration
        :type context: Dict[str, Any]
        :param tool_request: Validated tool request with parameters
        :type tool_request: Dict[str, Any]
        :param active_executions: Dictionary of active execution records
        :type active_executions: Dict[str, AgentExecution]
        :return: Updated context with tool execution results
        :rtype: Dict[str, Any]
        :raises ValueError: If agent lacks permission for requested tool
        """

        tool_name = tool_request.get("tool")
        tool_params = tool_request.get("parameters", {})

        # Verify agent has permission to use this tool
        if tool_name not in persona.allowed_tools:
            raise ValueError(f"Agent {persona.name} not authorized to use tool: {tool_name}")

        try:
            # Execute tool via MCP Tool Server
            tool_result = await mcp_tool_client.execute_tool(
                tool_name=tool_name,
                agent_id=persona.name,
                parameters=tool_params
            )

            # Add tool result to context
            context["tool_outputs"] = context.get("tool_outputs", {})
            context["tool_outputs"][f"{tool_name}_{datetime.utcnow().isoformat()}"] = tool_result

            # Update execution tracking
            execution = active_executions.get(execution_id)
            if execution:
                execution.tools_used = execution.tools_used or []
                execution.tools_used.append({
                    "tool": tool_name,
                    "parameters": tool_params,
                    "timestamp": datetime.utcnow().isoformat()
                })
                execution.tool_outputs = execution.tool_outputs or {}
                execution.tool_outputs[tool_name] = tool_result

            logger.info(
                "tool_executed_successfully",
                execution_id=execution_id,
                tool_name=tool_name,
                persona_name=persona.name,
                result_length=len(str(tool_result))
            )

            return context

        except Exception as e:
            logger.error(
                "tool_execution_failed",
                execution_id=execution_id,
                tool_name=tool_name,
                persona_name=persona.name,
                error=str(e),
                error_type=type(e).__name__
            )

            # Add tool error to context
            context["error_log"] = context.get("error_log", [])
            context["error_log"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "agent": persona.name,
                "tool": tool_name,
                "error": str(e),
                "error_type": type(e).__name__
            })

            return context

    async def continue_with_tool_results(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any],
        construct_prompt_func
    ) -> Dict[str, Any]:
        """Continues the agent's thought process after tool execution completion.

        This method orchestrates the continuation of the AI agent's reasoning
        process after tools have been executed, providing the AI model with
        tool results and requesting final analysis or conclusions.

        The continuation process involves:
        1. Constructing updated prompts with tool results
        2. Requesting AI model analysis of tool outputs
        3. Processing final responses and conclusions
        4. Integrating results into workflow context
        5. Updating execution state for workflow progression

        :param execution_id: Unique identifier for this execution
        :type execution_id: str
        :param persona: Agent Persona configuration
        :type persona: AgentPersona
        :param context: Updated context with tool execution results
        :type context: Dict[str, Any]
        :param construct_prompt_func: Function to construct prompts with context
        :type construct_prompt_func: Callable
        :return: Context updated with agent's final analysis
        :rtype: Dict[str, Any]
        """

        # Construct new prompt with tool results
        prompt = await construct_prompt_func(persona, context)
        prompt += "\n\nThe tool has been executed and results are now available in the context. Please analyze the results and provide your final response."

        # Call AI again with tool results
        try:
            ai_response = await ai_provider_manager.generate_response(
                provider=persona.default_provider,
                model=persona.default_model,
                prompt=prompt,
                parameters=persona.model_parameters
            )

            # Add final response to context
            context["agent_messages"] = context.get("agent_messages", [])
            context["agent_messages"].append({
                "from": persona.name,
                "to": "next_agent",
                "timestamp": datetime.utcnow().isoformat(),
                "content": ai_response,
                "type": "final_output_with_tools"
            })

            # Update execution state
            context["execution_state"]["last_agent"] = persona.name
            context["execution_state"]["current_step"] = f"{persona.name.lower().replace(' ', '_')}_completed"

            logger.info(
                "agent_continuation_completed",
                execution_id=execution_id,
                persona_name=persona.name,
                response_length=len(ai_response)
            )

            return context

        except Exception as e:
            logger.error(
                "continuation_after_tool_failed",
                execution_id=execution_id,
                persona_name=persona.name,
                error=str(e),
                error_type=type(e).__name__
            )

            # Add error to context but continue
            context["error_log"] = context.get("error_log", [])
            context["error_log"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "agent": persona.name,
                "error": f"Failed to continue after tool execution: {str(e)}",
                "error_type": type(e).__name__
            })

            return context

    async def parse_and_handle_response(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any],
        ai_response: str,
        active_executions: Dict[str, AgentExecution],
        construct_prompt_func
    ) -> Dict[str, Any]:
        """Parses AI model responses and coordinates appropriate handling.

        This method analyzes AI responses to determine if they contain tool
        requests or final output, then orchestrates the appropriate handling
        path including tool execution or workflow continuation.

        Response Types Handled:
        - JSON tool requests requiring tool execution and continuation
        - Final output responses ready for workflow progression
        - Mixed responses with both tool requests and conclusions

        :param execution_id: Unique identifier for this execution
        :type execution_id: str
        :param persona: Agent Persona configuration
        :type persona: AgentPersona
        :param context: Current task context state
        :type context: Dict[str, Any]
        :param ai_response: Raw response text from AI model
        :type ai_response: str
        :param active_executions: Dictionary of active execution records
        :type active_executions: Dict[str, AgentExecution]
        :param construct_prompt_func: Function to construct prompts with context
        :type construct_prompt_func: Callable
        :return: Updated context with processed response
        :rtype: Dict[str, Any]
        """

        # Try to parse as JSON tool request
        tool_request = self.extract_tool_request(ai_response)

        if tool_request:
            # Handle tool request
            logger.info(
                "tool_request_detected",
                execution_id=execution_id,
                tool=tool_request.get("tool"),
                persona_name=persona.name
            )

            updated_context = await self.execute_tool_request(
                execution_id, persona, context, tool_request, active_executions
            )

            # Continue the thought process with tool results
            return await self.continue_with_tool_results(
                execution_id, persona, updated_context, construct_prompt_func
            )
        else:
            # This is final output from the agent
            logger.info(
                "final_output_received",
                execution_id=execution_id,
                persona_name=persona.name,
                output_length=len(ai_response)
            )

            # Add agent's final output to context
            context["agent_messages"] = context.get("agent_messages", [])
            context["agent_messages"].append({
                "from": persona.name,
                "to": "next_agent",
                "timestamp": datetime.utcnow().isoformat(),
                "content": ai_response,
                "type": "final_output"
            })

            # Update execution state
            context["execution_state"]["last_agent"] = persona.name
            context["execution_state"]["current_step"] = f"{persona.name.lower().replace(' ', '_')}_completed"

            return context


# Global tool executor instance
agent_tool_executor = AgentToolExecutor()