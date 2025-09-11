"""
TeamPlayer Orchestration System for MYCELIS Platform.

The TeamPlayer system manages AI Teams composed of multiple specialized agents
that work together on complex business tasks. Teams coordinate their efforts
through structured workflows and communication protocols.
"""

from .orchestrator import TeamOrchestrator
from .definitions import TeamDefinition, AgentDefinition, WorkflowStep
from .execution import TaskExecutionEngine

__all__ = [
    "TeamOrchestrator",
    "TeamDefinition", 
    "AgentDefinition",
    "WorkflowStep",
    "TaskExecutionEngine"
]