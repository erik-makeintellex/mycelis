"""
Agent Workflow Orchestrator - Workflow Coordination and Continuation.

This module handles workflow orchestration, agent sequence management, and
task completion coordination for the Agent Runtime service. It provides
specialized functionality for managing multi-agent workflows and coordinating
agent transitions in complex task execution sequences.
"""

from typing import Any, Dict

from app.core.logging import get_logger
from app.services.event_publisher import event_publisher

logger = get_logger(__name__)


class AgentWorkflowOrchestrator:
    """Orchestrates multi-agent workflows and coordinates agent transitions.

    This service manages the workflow coordination aspects of agent execution,
    including agent sequence navigation, next agent identification, task
    completion detection, and workflow state management. It provides
    event-driven coordination for sophisticated multi-agent workflows.

    Core Responsibilities:
    1. Agent sequence position tracking and navigation
    2. Next agent identification and triggering
    3. Task completion detection and notification
    4. Comprehensive workflow state management
    5. Event-driven coordination via NATS messaging
    6. Workflow progression monitoring and logging

    Architecture:
    - Event-driven workflow coordination via NATS messaging
    - Agent sequence position tracking and management
    - Task completion detection and notification
    - Comprehensive workflow state monitoring

    This orchestrator enables sophisticated multi-agent workflows where
    agents collaborate in sequence to complete complex tasks with proper
    coordination and state management.
    """

    def __init__(self):
        """Initialize the Agent Workflow Orchestrator."""
        pass

    async def handle_workflow_continuation(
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

        logger.debug(
            "workflow_continuation_analysis",
            task_id=task_id,
            current_agent=current_agent,
            agent_sequence=agent_sequence,
            sequence_length=len(agent_sequence)
        )

        # Find current position in sequence
        current_index = self._find_agent_position_in_sequence(
            agent_sequence, current_agent
        )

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
                next_agent=next_agent_type,
                current_index=current_index,
                total_agents=len(agent_sequence)
            )
        else:
            # Workflow complete
            context["execution_state"]["completion_status"] = "completed"
            await event_publisher.publish_task_complete(task_id, context)

            logger.info(
                "workflow_completed",
                task_id=task_id,
                final_agent=current_agent,
                total_agents_processed=len(agent_sequence)
            )

    def _find_agent_position_in_sequence(
        self,
        agent_sequence: list,
        current_agent: str
    ) -> int:
        """Finds the current agent's position in the workflow sequence.

        This method locates the current agent within the defined workflow
        sequence to determine the next step in the multi-agent workflow.

        :param agent_sequence: List of agent types in workflow order
        :type agent_sequence: list
        :param current_agent: Name of the current agent
        :type current_agent: str
        :return: Index position of current agent or -1 if not found
        :rtype: int
        """
        current_index = -1
        current_agent_lower = current_agent.lower()

        for i, agent_type in enumerate(agent_sequence):
            if agent_type in current_agent_lower:
                current_index = i
                break

        logger.debug(
            "agent_position_found",
            current_agent=current_agent,
            current_index=current_index,
            sequence_length=len(agent_sequence)
        )

        return current_index

    def get_workflow_status(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Gets comprehensive workflow status information.

        This method extracts and analyzes workflow status from the context,
        providing detailed information about workflow progression, agent
        sequence position, and completion status.

        :param context: Current task context with execution state
        :type context: Dict[str, Any]
        :return: Comprehensive workflow status information
        :rtype: Dict[str, Any]
        """
        execution_state = context.get("execution_state", {})
        agent_sequence = execution_state.get("agent_sequence", [])
        current_agent = execution_state.get("last_agent", "")
        completion_status = execution_state.get("completion_status", "pending")

        current_index = self._find_agent_position_in_sequence(
            agent_sequence, current_agent
        )

        status = {
            "agent_sequence": agent_sequence,
            "current_agent": current_agent,
            "current_agent_index": current_index,
            "total_agents": len(agent_sequence),
            "completion_status": completion_status,
            "agents_completed": current_index + 1 if current_index >= 0 else 0,
            "agents_remaining": max(0, len(agent_sequence) - (current_index + 1)) if current_index >= 0 else len(agent_sequence),
            "progress_percentage": round(((current_index + 1) / len(agent_sequence)) * 100, 1) if agent_sequence and current_index >= 0 else 0
        }

        logger.debug(
            "workflow_status_calculated",
            **status
        )

        return status

    def is_workflow_complete(self, context: Dict[str, Any]) -> bool:
        """Determines if the workflow has completed execution.

        This method analyzes the context to determine if all agents in
        the workflow sequence have completed their execution.

        :param context: Current task context with execution state
        :type context: Dict[str, Any]
        :return: True if workflow is complete, False otherwise
        :rtype: bool
        """
        execution_state = context.get("execution_state", {})
        completion_status = execution_state.get("completion_status", "pending")
        agent_sequence = execution_state.get("agent_sequence", [])
        current_agent = execution_state.get("last_agent", "")

        # Check explicit completion status
        if completion_status == "completed":
            return True

        # Check if we've reached the end of the sequence
        if agent_sequence and current_agent:
            current_index = self._find_agent_position_in_sequence(
                agent_sequence, current_agent
            )
            is_last_agent = current_index >= 0 and current_index == len(agent_sequence) - 1

            logger.debug(
                "workflow_completion_check",
                completion_status=completion_status,
                current_index=current_index,
                sequence_length=len(agent_sequence),
                is_last_agent=is_last_agent
            )

            return is_last_agent

        return False


# Global workflow orchestrator instance
agent_workflow_orchestrator = AgentWorkflowOrchestrator()