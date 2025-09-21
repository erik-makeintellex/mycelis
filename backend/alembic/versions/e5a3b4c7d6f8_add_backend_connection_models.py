"""Add Backend Connection models for multi-provider agent infrastructure

Revision ID: e5a3b4c7d6f8
Revises: 00097e963197
Create Date: 2025-09-20 21:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'e5a3b4c7d6f8'
down_revision: Union[str, Sequence[str], None] = '00097e963197'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - Add Backend Connection models."""

    # Create backend_connections table
    op.create_table('backend_connections',
        sa.Column('connection_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('connection_type', sa.String(length=50), nullable=False),
        sa.Column('host', sa.String(length=255), nullable=True),
        sa.Column('port', sa.Integer(), nullable=True),
        sa.Column('base_url', sa.String(length=500), nullable=True),
        sa.Column('api_key', sa.Text(), nullable=True),
        sa.Column('api_key_hash', sa.String(length=64), nullable=True),
        sa.Column('auth_header', sa.String(length=100), nullable=True),
        sa.Column('use_ssl', sa.Boolean(), nullable=True),
        sa.Column('verify_ssl', sa.Boolean(), nullable=True),
        sa.Column('vllm_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('ollama_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('lm_studio_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('external_api_config', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('available_models', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('last_health_check', sa.DateTime(timezone=True), nullable=True),
        sa.Column('health_status', sa.String(length=20), nullable=True),
        sa.Column('health_details', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('avg_response_time_ms', sa.Float(), nullable=True),
        sa.Column('total_requests', sa.Integer(), nullable=True),
        sa.Column('successful_requests', sa.Integer(), nullable=True),
        sa.Column('failed_requests', sa.Integer(), nullable=True),
        sa.Column('usage_stats', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('max_concurrent_requests', sa.Integer(), nullable=True),
        sa.Column('rate_limit_per_minute', sa.Integer(), nullable=True),
        sa.Column('token_limit_per_minute', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('last_used_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_by', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('connection_id')
    )

    # Create indexes for backend_connections
    op.create_index(op.f('ix_backend_connections_connection_id'), 'backend_connections', ['connection_id'], unique=False)
    op.create_index(op.f('ix_backend_connections_connection_type'), 'backend_connections', ['connection_type'], unique=False)
    op.create_index(op.f('ix_backend_connections_is_active'), 'backend_connections', ['is_active'], unique=False)
    op.create_index(op.f('ix_backend_connections_name'), 'backend_connections', ['name'], unique=False)

    # Create agent_persona_connections junction table
    op.create_table('agent_persona_connections',
        sa.Column('persona_id', sa.UUID(), nullable=False),
        sa.Column('connection_id', sa.UUID(), nullable=False),
        sa.Column('model_override', sa.String(length=100), nullable=True),
        sa.Column('is_primary', sa.Boolean(), nullable=True),
        sa.Column('is_fallback', sa.Boolean(), nullable=True),
        sa.Column('priority', sa.Integer(), nullable=True),
        sa.Column('model_parameters', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('persona_id', 'connection_id')
    )

    # Create backend_connection_templates table
    op.create_table('backend_connection_templates',
        sa.Column('template_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('connection_type', sa.String(length=50), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('default_config', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('is_system_template', sa.Boolean(), nullable=True),
        sa.Column('usage_count', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('created_by', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('template_id')
    )

    # Create indexes for backend_connection_templates
    op.create_index(op.f('ix_backend_connection_templates_connection_type'), 'backend_connection_templates', ['connection_type'], unique=False)
    op.create_index(op.f('ix_backend_connection_templates_name'), 'backend_connection_templates', ['name'], unique=False)
    op.create_index(op.f('ix_backend_connection_templates_template_id'), 'backend_connection_templates', ['template_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema - Remove Backend Connection models."""

    # Drop tables in reverse order
    op.drop_index(op.f('ix_backend_connection_templates_template_id'), table_name='backend_connection_templates')
    op.drop_index(op.f('ix_backend_connection_templates_name'), table_name='backend_connection_templates')
    op.drop_index(op.f('ix_backend_connection_templates_connection_type'), table_name='backend_connection_templates')
    op.drop_table('backend_connection_templates')

    op.drop_table('agent_persona_connections')

    op.drop_index(op.f('ix_backend_connections_name'), table_name='backend_connections')
    op.drop_index(op.f('ix_backend_connections_is_active'), table_name='backend_connections')
    op.drop_index(op.f('ix_backend_connections_connection_type'), table_name='backend_connections')
    op.drop_index(op.f('ix_backend_connections_connection_id'), table_name='backend_connections')
    op.drop_table('backend_connections')