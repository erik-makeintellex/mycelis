"""
SQLAlchemy model validators for MCP compliance.
"""

from sqlalchemy import event
from sqlalchemy.exc import StatementError

from app.schemas.mcp.validators import validate_xml_prompt, validate_mcp_document


def validate_agent_persona_system_prompt(mapper, connection, target):
    """
    Validates AgentPersona system_prompt field for XML structure.
    
    This validator is triggered before INSERT and UPDATE operations
    on the AgentPersona model to ensure system prompts follow the
    required XML structure per CLAUDE.md requirements.
    """
    if hasattr(target, 'system_prompt') and target.system_prompt:
        try:
            validate_xml_prompt(target.system_prompt)
        except ValueError as e:
            raise StatementError(
                f"Invalid system_prompt XML structure: {str(e)}",
                None, None
            )


def validate_task_context_data(mapper, connection, target):
    """
    Validates TaskContext context_data field for MCP Document compliance.
    
    This validator is triggered before INSERT and UPDATE operations
    on the TaskContext model to ensure context_data follows the
    MCP Document structure.
    """
    if hasattr(target, 'context_data') and target.context_data:
        try:
            validate_mcp_document(target.context_data)
        except (ValueError, TypeError) as e:
            raise StatementError(
                f"Invalid MCP Document structure: {str(e)}",
                None, None
            )


def register_model_validators():
    """
    Register all model validators with SQLAlchemy event listeners.
    
    This function should be called during application initialization
    to set up the validation event listeners.
    """
    from app.models.agent import AgentPersona
    from app.models.task import TaskContext
    
    # Register AgentPersona system_prompt validator
    event.listen(AgentPersona, 'before_insert', validate_agent_persona_system_prompt)
    event.listen(AgentPersona, 'before_update', validate_agent_persona_system_prompt)
    
    # Register TaskContext context_data validator  
    event.listen(TaskContext, 'before_insert', validate_task_context_data)
    event.listen(TaskContext, 'before_update', validate_task_context_data)