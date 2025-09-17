"""
Generic Agent Runtime - Interactive AI Agent Engine.

This is the core service that implements the "Thought Process" loop,
bringing AI agent personas to life through actual AI model integration.
Refactored to use specialized modules for context management and tool execution.
"""

from typing import Dict

from app.core.logging import get_logger
from app.models.agent import AgentExecution
from app.services.agent_execution_coordinator import agent_execution_coordinator
from app.services.agent_service_manager import agent_service_manager

logger = get_logger(__name__)


class AgentRuntime:
    """Core Interactive AI Agent Runtime implementing the complete thought process loop.

    This service is the heart of the MCP-compliant agentic platform, orchestrating
    the complete lifecycle of AI agent execution. It delegates specialized operations
    to dedicated service modules while maintaining the central coordination role.

    Core Responsibilities:
    1. Service lifecycle management via Agent Service Manager
    2. Execution state tracking and management
    3. Message processing coordination via Execution Coordinator
    4. High-level workflow orchestration and monitoring

    Architecture:
    - Modular design with specialized service components
    - Event-driven processing via NATS JetStream
    - Database-backed execution state management
    - Fault-tolerant execution with comprehensive monitoring

    This runtime enables the creation of sophisticated AI workflows where
    multiple specialized agents collaborate to complete complex tasks through
    a clean, modular architecture that ensures maintainability and reliability.
    """

    def __init__(self):
        """Initialize the Agent Runtime with execution tracking."""
        self.active_executions: Dict[str, AgentExecution] = {}

    async def start(self) -> None:
        """Starts the Agent Runtime service with full NATS integration.

        This method delegates service initialization to the Agent Service Manager
        and provides the message processing callback for NATS message handling.

        :raises Exception: If service initialization fails
        """
        await agent_service_manager.start_service(self._handle_agent_process)

    async def stop(self) -> None:
        """Gracefully shuts down the Agent Runtime service.

        This method delegates service shutdown to the Agent Service Manager.
        """
        await agent_service_manager.stop_service()

    async def _handle_agent_process(self, msg) -> None:
        """Delegates agent processing to the execution coordinator.

        This method serves as the entry point for NATS message processing,
        delegating the complete execution workflow to the specialized
        Agent Execution Coordinator while maintaining execution state tracking.

        :param msg: NATS message containing task and context data
        :type msg: nats.Msg
        """
        await agent_execution_coordinator.handle_agent_process(msg, self.active_executions)

    def get_active_executions(self) -> Dict[str, AgentExecution]:
        """Get the current active executions dictionary.

        :return: Dictionary of active agent executions
        :rtype: Dict[str, AgentExecution]
        """
        return self.active_executions

    def get_execution_count(self) -> int:
        """Get the number of currently active executions.

        :return: Number of active executions
        :rtype: int
        """
        return len(self.active_executions)

    def is_running(self) -> bool:
        """Check if the runtime service is currently running.

        :return: True if service is running, False otherwise
        :rtype: bool
        """
        return agent_service_manager.is_running()

    def get_service_status(self) -> dict:
        """Get comprehensive service status information.

        :return: Dictionary containing service status details
        :rtype: dict
        """
        return {
            "running": self.is_running(),
            "active_executions": self.get_execution_count(),
            "execution_ids": list(self.active_executions.keys()),
            "service_manager_connected": agent_service_manager.get_nats_connection() is not None,
            "jetstream_available": agent_service_manager.get_jetstream_context() is not None
        }


# Global agent runtime instance
agent_runtime = AgentRuntime()