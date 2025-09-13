"""Add critical foreign key constraints for data integrity

Revision ID: a61a59feef4d
Revises: 1dba2ecfe7bc
Create Date: 2025-09-13 05:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a61a59feef4d'
down_revision: Union[str, Sequence[str], None] = '1dba2ecfe7bc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add critical foreign key constraints for data integrity."""
    # Add foreign key constraint from task_contexts to tasks
    op.create_foreign_key(
        'fk_task_contexts_task_id',
        'task_contexts',
        'tasks',
        ['task_id'],
        ['task_id'],
        ondelete='CASCADE'
    )
    
    # Add foreign key constraint from agent_executions to agent_personas
    op.create_foreign_key(
        'fk_agent_executions_persona_id',
        'agent_executions',
        'agent_personas',
        ['persona_id'],
        ['persona_id'],
        ondelete='RESTRICT'
    )
    
    # Add foreign key constraint from agent_executions to tasks
    op.create_foreign_key(
        'fk_agent_executions_task_id',
        'agent_executions',
        'tasks',
        ['task_id'],
        ['task_id'],
        ondelete='CASCADE'
    )


def downgrade() -> None:
    """Remove foreign key constraints."""
    op.drop_constraint('fk_agent_executions_task_id', 'agent_executions', type_='foreignkey')
    op.drop_constraint('fk_agent_executions_persona_id', 'agent_executions', type_='foreignkey')
    op.drop_constraint('fk_task_contexts_task_id', 'task_contexts', type_='foreignkey')