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

        Enhanced with Pillar V Agentic Society Framework:
        - Team Lead role identification and sequencing
        - Lead Communicator final output responsibility
        - Multi-agent team coordination
        - Role-based workflow progression

        :param task_id: Unique identifier of the task being processed
        :type task_id: str
        :param context: Current task context with execution state
        :type context: Dict[str, Any]
        """

        execution_state = context.get("execution_state", {})
        agent_sequence = execution_state.get("agent_sequence", [])
        current_agent = execution_state.get("last_agent", "")
        team_composition = execution_state.get("team_composition", {})

        logger.debug(
            "workflow_continuation_analysis",
            task_id=task_id,
            current_agent=current_agent,
            agent_sequence=agent_sequence,
            sequence_length=len(agent_sequence),
            team_composition=team_composition
        )

        # Enhanced role-based workflow logic
        current_index = self._find_agent_position_in_sequence(
            agent_sequence, current_agent
        )

        # Check if we have role-based team composition
        if team_composition and "agents" in team_composition:
            await self._handle_role_based_workflow(
                task_id, context, current_index, team_composition
            )
        else:
            # Fallback to legacy sequence-based workflow
            await self._handle_sequence_based_workflow(
                task_id, context, current_index, agent_sequence, current_agent
            )

    async def _handle_role_based_workflow(
        self,
        task_id: str,
        context: Dict[str, Any],
        current_index: int,
        team_composition: Dict[str, Any]
    ) -> None:
        """Handle workflow with Agentic Society Framework roles.

        Implements Team Lead and Lead Communicator coordination logic.

        :param task_id: Task identifier
        :param context: Task context
        :param current_index: Current agent position
        :param team_composition: Team structure with roles
        """
        agents = team_composition.get("agents", [])
        execution_state = context.get("execution_state", {})

        # Identify agent roles
        team_lead = self._find_agent_by_role(agents, "team_lead")
        lead_communicator = self._find_agent_by_role(agents, "lead_communicator")
        worker_agents = self._find_agents_by_role(agents, "worker")

        # Team Lead orchestrates worker sequence
        if team_lead and current_index >= 0 and current_index + 1 < len(worker_agents):
            next_worker = worker_agents[current_index + 1]

            # Publish to next worker agent
            await event_publisher.publish_agent_process(
                task_id, next_worker["agent_type"], context
            )

            logger.info(
                "team_lead_workflow_continuation",
                task_id=task_id,
                team_lead=team_lead["agent_type"],
                next_worker=next_worker["agent_type"],
                remaining_workers=len(worker_agents) - (current_index + 2)
            )

        elif lead_communicator and self._all_workers_complete(agents, execution_state):
            # All workers complete, trigger Lead Communicator
            await event_publisher.publish_agent_process(
                task_id, lead_communicator["agent_type"], context
            )

            logger.info(
                "lead_communicator_triggered",
                task_id=task_id,
                lead_communicator=lead_communicator["agent_type"],
                completed_workers=len(worker_agents)
            )

        else:
            # Workflow complete
            await self._complete_workflow(task_id, context)

    async def _handle_sequence_based_workflow(
        self,
        task_id: str,
        context: Dict[str, Any],
        current_index: int,
        agent_sequence: list,
        current_agent: str
    ) -> None:
        """Handle legacy sequence-based workflow."""
        if current_index >= 0 and current_index + 1 < len(agent_sequence):
            next_agent_type = agent_sequence[current_index + 1]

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
            await self._complete_workflow(task_id, context)

    async def _complete_workflow(self, task_id: str, context: Dict[str, Any]) -> None:
        """Complete the workflow and publish task completion."""
        context["execution_state"]["completion_status"] = "completed"
        await event_publisher.publish_task_complete(task_id, context)

        logger.info(
            "workflow_completed",
            task_id=task_id,
            completion_timestamp=context.get("timestamp")
        )

    def _find_agent_by_role(self, agents: list, role: str) -> Dict[str, Any]:
        """Find agent with specific role in team composition."""
        for agent in agents:
            if agent.get("role") == role:
                return agent
        return None

    def _find_agents_by_role(self, agents: list, role: str) -> list:
        """Find all agents with specific role."""
        return [agent for agent in agents if agent.get("role") == role]

    def _all_workers_complete(self, agents: list, execution_state: Dict[str, Any]) -> bool:
        """Check if all worker agents have completed their tasks."""
        worker_agents = self._find_agents_by_role(agents, "worker")
        completed_agents = execution_state.get("completed_agents", [])

        for worker in worker_agents:
            if worker["agent_type"] not in completed_agents:
                return False
        return True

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