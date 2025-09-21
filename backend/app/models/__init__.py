"""SQLAlchemy Models Package."""

from .agent import AgentPersona, ToolDefinition, AgentExecution
from .task import TaskContext, Task, TaskOutput, Team
from .structured_outputs import StructuredOutput
from .backend_connection import BackendConnection, AgentPersonaConnection, BackendConnectionTemplate
from .validators import register_model_validators

# Register MCP compliance validators
register_model_validators()

__all__ = [
    "AgentPersona",
    "ToolDefinition",
    "AgentExecution",
    "Task",
    "TaskContext",
    "TaskOutput",
    "Team",
    "StructuredOutput",
    "BackendConnection",
    "AgentPersonaConnection",
    "BackendConnectionTemplate",
    "register_model_validators"
]