"""
Agent Execution Coordinator - Message Processing and Execution Orchestration.

This module handles the complete agent execution workflow from NATS message
receipt to result publication. It orchestrates persona loading, context
preparation, AI model interaction, tool execution, and workflow continuation
with comprehensive error handling and execution tracking.
"""

import json
import uuid
from datetime import datetime
from typing import Any, Dict

from app.core.database import get_session
from app.core.logging import get_logger
from app.models.agent import AgentExecution
from app.services.agent_context_manager import agent_context_manager
from app.services.agent_tool_executor import agent_tool_executor
from app.services.agent_workflow_orchestrator import agent_workflow_orchestrator
from app.services.ai_provider import ai_provider_manager
from app.services.event_publisher import event_publisher

logger = get_logger(__name__)


class AgentExecutionCoordinator:
    """Coordinates complete agent execution workflows from message to result.

    This service handles the orchestration of agent execution workflows,
    managing the complete lifecycle from NATS message processing through
    AI model interaction, tool execution, and result publication.

    Core Responsibilities:
    1. NATS message parsing and validation
    2. Agent Persona and context loading coordination
    3. Execution record creation and lifecycle management
    4. AI model interaction and response processing
    5. Tool execution coordination and result integration
    6. Workflow continuation and completion handling
    7. Comprehensive execution tracking and audit logging

    Architecture:
    - Event-driven processing with NATS message handling
    - Database-backed execution state management
    - Multi-component coordination for complete workflow
    - Comprehensive error handling and recovery
    - Real-time progress tracking and monitoring

    This coordinator enables sophisticated AI agent workflows by orchestrating
    all components required for complete agent execution and collaboration.
    """

    def __init__(self):
        """Initialize the Agent Execution Coordinator."""
        pass

    async def handle_agent_process(
        self,
        msg,
        active_executions: Dict[str, AgentExecution]
    ) -> None:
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
        :param active_executions: Dictionary of active execution records
        :type active_executions: Dict[str, AgentExecution]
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
                persona, task_context = await agent_context_manager.load_persona_and_context(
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

                active_executions[execution_id] = execution

            # Execute the agent's thought process
            updated_context = await self._execute_thought_process(
                execution_id, persona, context, active_executions
            )

            # Update execution record with results
            async with get_session() as session:
                execution = active_executions.get(execution_id)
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
            await agent_workflow_orchestrator.handle_workflow_continuation(task_id, updated_context)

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
            if execution_id in active_executions:
                async with get_session() as session:
                    execution = active_executions[execution_id]
                    execution.status = "failed"
                    execution.error_message = str(e)
                    execution.completed_at = datetime.utcnow()
                    session.add(execution)
                    await session.commit()

                del active_executions[execution_id]

            # NAK the message for retry
            await msg.nak()

    async def _execute_thought_process(
        self,
        execution_id: str,
        persona,
        context: Dict[str, Any],
        active_executions: Dict[str, AgentExecution]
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
        :param context: Current task context and state
        :type context: Dict[str, Any]
        :param active_executions: Dictionary of active execution records
        :type active_executions: Dict[str, AgentExecution]
        :return: Updated context with agent's contribution
        :rtype: Dict[str, Any]
        """
        try:
            # Construct detailed prompt for the AI model
            prompt = await agent_context_manager.construct_agent_prompt(persona, context)

            # Update execution record with prompt
            execution = active_executions.get(execution_id)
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
            updated_context = await agent_tool_executor.parse_and_handle_response(
                execution_id, persona, context, ai_response, active_executions,
                agent_context_manager.construct_agent_prompt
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
            context = agent_context_manager.add_error_to_context(
                context, persona.name, str(e), type(e).__name__
            )
            context["execution_state"]["completion_status"] = "error"

            return context


# Global execution coordinator instance
agent_execution_coordinator = AgentExecutionCoordinator()