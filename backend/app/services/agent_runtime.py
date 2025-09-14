"""
Generic Agent Runtime - Interactive AI Agent Engine.

This is the core service that implements the "Thought Process" loop,
bringing AI agent personas to life through actual AI model integration.
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

import nats
from nats.js import JetStreamContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_session
from app.core.logging import get_logger
from app.models.agent import AgentPersona, AgentExecution
from app.models.task import TaskContext
from app.services.ai_provider import ai_provider_manager
from app.services.tool_executor import tool_executor
from app.services.event_publisher import event_publisher

logger = get_logger(__name__)


class AgentRuntime:
    """Core Interactive AI Agent Runtime implementing the complete thought process loop.

    This service is the heart of the MCP-compliant agentic platform, orchestrating
    the complete lifecycle of AI agent execution. It integrates multiple components
    including persona management, AI model interaction, tool execution, and
    workflow coordination to bring Agent Personas to life.

    Core Responsibilities:
    1. NATS message processing and workflow orchestration
    2. Agent Persona loading and configuration management
    3. Intelligent prompt construction with context integration
    4. Multi-provider AI model communication and response handling
    5. Tool request parsing and secure execution coordination
    6. Context state management and persistence
    7. Workflow continuation and task completion handling
    8. Comprehensive execution tracking and audit logging

    Architecture:
    - Event-driven processing via NATS JetStream
    - Database-backed persona and execution state management
    - Multi-step thought processes with tool integration
    - Fault-tolerant execution with retry mechanisms
    - Real-time progress tracking and monitoring

    This runtime enables the creation of sophisticated AI workflows where
    multiple specialized agents collaborate to complete complex tasks.
    """
    
    def __init__(self):
        self.nc: Optional[nats.NATS] = None
        self.js: Optional[JetStreamContext] = None
        self.running = False
        self.active_executions: Dict[str, AgentExecution] = {}
        
        # NATS subjects this runtime handles
        self.agent_process_subject = "task.agent.*.process"
        self.context_update_subject = "task.context.updated"
        self.agent_complete_subject = "task.agent.complete"
    
    async def start(self) -> None:
        """Starts the Agent Runtime service with full NATS integration.

        This method initializes the complete runtime infrastructure including
        NATS connections, JetStream configuration, subscription setup, and
        service lifecycle management. It establishes durable subscriptions
        for reliable message processing.

        :raises Exception: If service initialization fails
        """
        try:
            # Connect to NATS
            self.nc = await nats.connect(settings.NATS_URL)
            self.js = self.nc.jetstream()
            
            # Ensure streams exist
            await self._ensure_streams()
            
            # Subscribe to agent processing requests
            await self.js.subscribe(
                subject=self.agent_process_subject,
                cb=self._handle_agent_process,
                durable="agent_runtime_processor",
                config=nats.js.api.ConsumerConfig(
                    ack_policy=nats.js.api.AckPolicy.EXPLICIT,
                    max_deliver=3,
                    ack_wait=300,  # 5 minutes for AI processing
                )
            )
            
            self.running = True
            logger.info("agent_runtime_service_started")
            
            # Keep service running
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(
                "agent_runtime_start_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    async def stop(self) -> None:
        """Gracefully shuts down the Agent Runtime service.

        This method ensures proper cleanup of NATS connections, completion
        of active executions, and safe service termination.
        """
        self.running = False
        if self.nc:
            await self.nc.close()
        
        logger.info("agent_runtime_service_stopped")
    
    async def _ensure_streams(self) -> None:
        """Ensures all required NATS JetStream streams are properly configured.

        This method creates missing streams with appropriate configuration
        for reliable message processing, including retention policies and
        durability settings for enterprise-grade reliability.
        """
        streams_config = [
            {
                "name": "TASKS",
                "subjects": ["task.>"],
                "retention": "workqueue",
                "max_age": 24 * 60 * 60,  # 24 hours
            }
        ]
        
        for stream_config in streams_config:
            try:
                await self.js.stream_info(stream_config["name"])
            except:
                await self.js.add_stream(
                    name=stream_config["name"],
                    subjects=stream_config["subjects"],
                    retention=stream_config["retention"],
                    max_age=stream_config["max_age"]
                )
                logger.info(
                    "jetstream_stream_created",
                    stream_name=stream_config["name"]
                )
    
    async def _handle_agent_process(self, msg) -> None:
        """Handles agent processing requests - the core thought process implementation.

        This method orchestrates the complete agent execution workflow from
        message receipt to result publication. It manages persona loading,
        context preparation, AI model interaction, tool execution, and
        workflow continuation with comprehensive error handling.

        The method implements the complete "Thought Process" loop:
        1. Message parsing and validation
        2. Agent Persona and context loading
        3. Execution record creation and tracking
        4. Thought process execution with AI model
        5. Result processing and context updates
        6. Workflow continuation or completion
        7. Comprehensive audit logging

        :param msg: NATS message containing task and context data
        :type msg: nats.Msg
        """
        execution_start = datetime.utcnow()
        execution_id = str(uuid.uuid4())
        
        try:
            # Parse incoming message
            data = json.loads(msg.data.decode())
            task_id = data.get("task_id")
            context = data.get("context", {})
            
            # Extract agent type from subject (e.g., task.agent.researcher.process -> researcher)
            subject_parts = msg.subject.split(".")
            agent_type = subject_parts[2] if len(subject_parts) > 2 else "unknown"
            
            logger.info(
                "agent_processing_started",
                execution_id=execution_id,
                task_id=task_id,
                agent_type=agent_type
            )
            
            # Load agent persona and context from database
            async with get_session() as session:
                persona, task_context = await self._load_persona_and_context(
                    session, agent_type, task_id
                )
                
                if not persona:
                    raise ValueError(f"Agent persona not found for type: {agent_type}")
                
                if not task_context:
                    raise ValueError(f"Task context not found: {task_id}")
                
                # Create execution record
                execution = AgentExecution(
                    execution_id=uuid.UUID(execution_id),
                    persona_id=persona.persona_id,
                    task_id=uuid.UUID(task_id),
                    execution_step=context.get("execution_state", {}).get("current_step", "unknown"),
                    model_provider=persona.default_provider,
                    model_name=persona.default_model,
                    model_parameters=persona.model_parameters,
                    status="running",
                    started_at=execution_start
                )
                session.add(execution)
                await session.commit()
                
                self.active_executions[execution_id] = execution
            
            # Execute the agent's thought process
            updated_context = await self._execute_thought_process(
                execution_id, persona, context
            )
            
            # Update execution record with results
            async with get_session() as session:
                execution = self.active_executions.get(execution_id)
                if execution:
                    execution.status = "completed"
                    execution.completed_at = datetime.utcnow()
                    execution.processing_time_ms = int(
                        (execution.completed_at - execution.started_at).total_seconds() * 1000
                    )
                    
                    # Update persona usage tracking
                    persona.usage_count += 1
                    persona.last_used_at = datetime.utcnow()
                    
                    session.add(execution)
                    session.add(persona)
                    await session.commit()
            
            # Publish updated context
            await event_publisher.publish_context_update(
                task_id, updated_context, f"agent_runtime_{agent_type}"
            )
            
            # Determine next step and publish if needed
            await self._handle_workflow_continuation(task_id, updated_context)
            
            # Acknowledge message
            await msg.ack()
            
            logger.info(
                "agent_processing_completed",
                execution_id=execution_id,
                task_id=task_id,
                agent_type=agent_type
            )
            
        except Exception as e:
            logger.error(
                "agent_processing_failed",
                execution_id=execution_id,
                task_id=data.get("task_id") if 'data' in locals() else "unknown",
                agent_type=subject_parts[2] if 'subject_parts' in locals() and len(subject_parts) > 2 else "unknown",
                error=str(e),
                error_type=type(e).__name__
            )
            
            # Update execution record with error
            if execution_id in self.active_executions:
                async with get_session() as session:
                    execution = self.active_executions[execution_id]
                    execution.status = "failed"
                    execution.error_message = str(e)
                    execution.completed_at = datetime.utcnow()
                    session.add(execution)
                    await session.commit()
                
                del self.active_executions[execution_id]
            
            # NAK the message for retry
            await msg.nak()
    
    async def _load_persona_and_context(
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
        
        # Load persona by name/type (for now, we'll use a simple mapping)
        # In production, this would be more sophisticated
        persona_name_mapping = {
            "researcher": "Financial Researcher",
            "writer": "Report Writer",
            "analyst": "Senior Analyst"
        }
        
        persona_name = persona_name_mapping.get(agent_type, agent_type.title())
        
        # Load persona
        persona_result = await session.execute(
            select(AgentPersona)
            .where(AgentPersona.name.ilike(f"%{persona_name}%"))
            .where(AgentPersona.is_active == True)
            .limit(1)
        )
        persona = persona_result.scalar_one_or_none()
        
        # Load task context
        context_result = await session.execute(
            select(TaskContext)
            .where(TaskContext.task_id == uuid.UUID(task_id))
        )
        task_context = context_result.scalar_one_or_none()
        
        return persona, task_context
    
    async def _execute_thought_process(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Executes the agent's core thought process using AI model integration.

        This is the heart of the Interactive AI Agent Runtime, where Agent
        Personas come to life through AI model interaction. It handles prompt
        construction, AI communication, response parsing, and context updates
        with comprehensive error handling and execution tracking.

        The method orchestrates:
        1. Intelligent prompt construction with context integration
        2. AI model communication via provider manager
        3. Response analysis for tool requests or final output
        4. Context state updates and result processing
        5. Execution metrics tracking and audit logging

        :param execution_id: Unique identifier for this execution instance
        :type execution_id: str
        :param persona: Agent Persona configuration and capabilities
        :type persona: AgentPersona
        :param context: Current task context and state
        :type context: Dict[str, Any]
        :return: Updated context with agent's contribution
        :rtype: Dict[str, Any]
        """
        try:
            # Construct detailed prompt for the AI model
            prompt = await self._construct_agent_prompt(persona, context)
            
            # Update execution record with prompt
            execution = self.active_executions.get(execution_id)
            if execution:
                execution.prompt_sent = prompt[:10000]  # Truncate for storage
            
            logger.debug(
                "ai_prompt_constructed",
                execution_id=execution_id,
                persona_name=persona.name,
                prompt_length=len(prompt)
            )
            
            # Call AI model
            ai_start_time = datetime.utcnow()
            ai_response = await ai_provider_manager.generate_response(
                provider=persona.default_provider,
                model=persona.default_model,
                prompt=prompt,
                parameters=persona.model_parameters
            )
            ai_end_time = datetime.utcnow()
            
            # Update execution record with AI response
            if execution:
                execution.ai_response = ai_response[:10000]  # Truncate for storage
                execution.ai_response_time_ms = int(
                    (ai_end_time - ai_start_time).total_seconds() * 1000
                )
            
            logger.debug(
                "ai_response_received",
                execution_id=execution_id,
                response_length=len(ai_response),
                response_time_ms=execution.ai_response_time_ms if execution else None
            )
            
            # Parse AI response for tool requests or final output
            updated_context = await self._parse_and_handle_response(
                execution_id, persona, context, ai_response
            )
            
            return updated_context
            
        except Exception as e:
            logger.error(
                "thought_process_execution_failed",
                execution_id=execution_id,
                persona_name=persona.name,
                error=str(e)
            )
            
            # Add error to context
            context["error_log"] = context.get("error_log", [])
            context["error_log"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "agent": persona.name,
                "error": str(e),
                "error_type": type(e).__name__
            })
            context["execution_state"]["completion_status"] = "error"
            
            return context
    
    async def _construct_agent_prompt(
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
                *[f"- {tool}: Use this for {self._get_tool_description(tool)}"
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
        
        return "\n".join(prompt_parts)
    
    def _get_tool_description(self, tool_name: str) -> str:
        """Provides human-readable descriptions for available tools.

        This method returns descriptive text for tools to help AI models
        understand when and how to use each tool effectively.

        :param tool_name: Name of the tool to describe
        :type tool_name: str
        :return: Human-readable description of the tool's purpose
        :rtype: str
        """
        tool_descriptions = {
            "internet_search": "searching the web for current information",
            "data_analysis": "analyzing and processing data",
            "document_analysis": "reading and analyzing documents",
            "financial_data": "accessing financial market data",
            "chart_generation": "creating charts and visualizations"
        }
        return tool_descriptions.get(tool_name, "performing specialized tasks")
    
    async def _parse_and_handle_response(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any],
        ai_response: str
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
        :return: Updated context with processed response
        :rtype: Dict[str, Any]
        """
        
        # Try to parse as JSON tool request
        tool_request = self._extract_tool_request(ai_response)
        
        if tool_request:
            # Handle tool request
            logger.info(
                "tool_request_detected",
                execution_id=execution_id,
                tool=tool_request.get("tool"),
                persona_name=persona.name
            )
            
            updated_context = await self._execute_tool_request(
                execution_id, persona, context, tool_request
            )
            
            # Continue the thought process with tool results
            return await self._continue_with_tool_results(
                execution_id, persona, updated_context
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
    
    def _extract_tool_request(self, ai_response: str) -> Optional[Dict[str, Any]]:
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
            return None
        except (json.JSONDecodeError, KeyError):
            return None
    
    async def _execute_tool_request(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any],
        tool_request: Dict[str, Any]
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
            # Execute tool
            tool_result = await tool_executor.execute_tool(
                tool_name, tool_params
            )
            
            # Add tool result to context
            context["tool_outputs"] = context.get("tool_outputs", {})
            context["tool_outputs"][f"{tool_name}_{datetime.utcnow().isoformat()}"] = tool_result
            
            # Update execution tracking
            execution = self.active_executions.get(execution_id)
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
                persona_name=persona.name
            )
            
            return context
            
        except Exception as e:
            logger.error(
                "tool_execution_failed",
                execution_id=execution_id,
                tool_name=tool_name,
                persona_name=persona.name,
                error=str(e)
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
    
    async def _continue_with_tool_results(
        self,
        execution_id: str,
        persona: AgentPersona,
        context: Dict[str, Any]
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
        :return: Context updated with agent's final analysis
        :rtype: Dict[str, Any]
        """
        
        # Construct new prompt with tool results
        prompt = await self._construct_agent_prompt(persona, context)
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
            
            return context
            
        except Exception as e:
            logger.error(
                "continuation_after_tool_failed",
                execution_id=execution_id,
                persona_name=persona.name,
                error=str(e)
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
    
    async def _handle_workflow_continuation(
        self,
        task_id: str,
        context: Dict[str, Any]
    ) -> None:
        """Orchestrates workflow continuation and task completion coordination.

        This method analyzes the current execution state to determine the
        next step in the agent workflow sequence, triggering appropriate
        continuation or completion events via NATS messaging.

        Workflow Management:
        - Agent sequence position tracking and navigation
        - Next agent identification and triggering
        - Task completion detection and notification
        - Comprehensive workflow state management
        - Event-driven coordination via NATS messaging

        :param task_id: Unique identifier of the task being processed
        :type task_id: str
        :param context: Current task context with execution state
        :type context: Dict[str, Any]
        """
        
        execution_state = context.get("execution_state", {})
        agent_sequence = execution_state.get("agent_sequence", [])
        current_agent = execution_state.get("last_agent", "")
        
        # Find current position in sequence
        current_index = -1
        for i, agent_type in enumerate(agent_sequence):
            if agent_type in current_agent.lower():
                current_index = i
                break
        
        # Determine next agent
        if current_index >= 0 and current_index + 1 < len(agent_sequence):
            next_agent_type = agent_sequence[current_index + 1]
            
            # Publish to next agent's processing subject
            await event_publisher.publish_agent_process(
                task_id, next_agent_type, context
            )
            
            logger.info(
                "workflow_continuation_triggered",
                task_id=task_id,
                current_agent=current_agent,
                next_agent=next_agent_type
            )
        else:
            # Workflow complete
            context["execution_state"]["completion_status"] = "completed"
            await event_publisher.publish_task_complete(task_id, context)
            
            logger.info(
                "workflow_completed",
                task_id=task_id,
                final_agent=current_agent
            )


# Global agent runtime instance
agent_runtime = AgentRuntime()