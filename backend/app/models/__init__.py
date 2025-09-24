"""SQLAlchemy Models Package."""

from .agent import AgentPersona, ToolDefinition, AgentExecution
from .task import TaskContext, Task, TaskOutput, Team
from .structured_outputs import StructuredOutput
from .meta_agent_generation import MetaAgentGeneration
from .backend_connection import BackendConnection, AgentPersonaConnection, BackendConnectionTemplate
from .mcp_profile import MCPProfile, AgentMCPAssignment, MCPToolExecution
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
    "MetaAgentGeneration",
    "BackendConnection",
    "AgentPersonaConnection",
    "BackendConnectionTemplate",
    "MCPProfile",
    "AgentMCPAssignment",
    "MCPToolExecution",
    "register_model_validators"
]
