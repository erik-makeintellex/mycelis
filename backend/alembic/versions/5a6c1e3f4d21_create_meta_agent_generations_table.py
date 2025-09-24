"""Create meta agent generations table

Revision ID: 5a6c1e3f4d21
Revises: 1643d1d6e013
Create Date: 2025-09-21 12:00:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '5a6c1e3f4d21'
down_revision: Union[str, Sequence[str], None] = '1643d1d6e013'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'meta_agent_generations',
        sa.Column('generation_id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('team_id', sa.String(length=255), nullable=False, index=True),
        sa.Column('nats_subject', sa.String(length=255), nullable=True),
        sa.Column('mission_snapshot', sa.Text(), nullable=True),
        sa.Column('payload', postgresql.JSONB(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index('ix_meta_agent_generations_team_id', 'meta_agent_generations', ['team_id'])


def downgrade() -> None:
    op.drop_index('ix_meta_agent_generations_team_id', table_name='meta_agent_generations')
    op.drop_table('meta_agent_generations')

