"""Seed baseline agent personas for Team Composer

Revision ID: 1643d1d6e013
Revises: 4f0a5c3f1f4f
Create Date: 2025-09-21 10:30:00.000000

"""
from __future__ import annotations

from datetime import datetime
import uuid
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "1643d1d6e013"
down_revision: Union[str, Sequence[str], None] = "4f0a5c3f1f4f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _baseline_personas() -> list[dict[str, object]]:
    now = datetime.utcnow()
    return [
        {
            "persona_id": uuid.UUID("5fb6f2b4-6aa2-4d5f-9f0a-6f7b6d5a2e10"),
            "name": "Insight Research Analyst",
            "description": "Synthesizes regulatory, market, and customer intel into concise briefs for the team lead.",
            "system_prompt": (
                "You are Insight, a research-forward analyst responsible for collecting and synthesizing"
                " signals from the open web and internal knowledge bases. Emphasize source citations,"
                " highlight anomalies, and surface urgent blockers for the lead."
            ),
            "allowed_tools": ["enhanced_web_search", "enhanced_file_system"],
            "default_provider": "openai",
            "default_model": "gpt-4o-mini",
            "model_parameters": {"temperature": 0.3, "max_tokens": 1400},
            "category": "research",
            "tags": ["research", "insight", "baseline"],
            "usage_count": 0,
            "is_active": True,
            "is_system": True,
            "created_by": "system",
            "created_at": now,
            "updated_at": now,
        },
        {
            "persona_id": uuid.UUID("f4b6a2f3-9474-4f9c-8d2e-6ad5c8f16c21"),
            "name": "Relay Content Writer",
            "description": "Turns analysis and guardrails into executive-ready narratives and action items.",
            "system_prompt": (
                "You own long-form and memo outputs for the team. Transform structured notes and guardrail"
                " instructions into clear summaries with next-step recommendations. Maintain the brand tone"
                " provided by the lead charter."
            ),
            "allowed_tools": ["write_text_file", "notifications"],
            "default_provider": "anthropic",
            "default_model": "claude-3-haiku-20240307",
            "model_parameters": {"temperature": 0.4, "max_tokens": 1600},
            "category": "content",
            "tags": ["writer", "relay", "baseline"],
            "usage_count": 0,
            "is_active": True,
            "is_system": True,
            "created_by": "system",
            "created_at": now,
            "updated_at": now,
        },
        {
            "persona_id": uuid.UUID("7e0d4a92-205a-4d65-82b3-d6c3b0c2c5f4"),
            "name": "Quality Reviewer",
            "description": "Validates outputs against guardrails, SLAs, and stakeholder requirements before delivery.",
            "system_prompt": (
                "Operate as the final reviewer for the team. Inspect handoffs for policy violations,"
                " missing escalation notes, and incomplete metrics. Provide pass/fail decisions with"
                " actionable remediation guidance."
            ),
            "allowed_tools": ["notifications"],
            "default_provider": "openai",
            "default_model": "gpt-4o-mini",
            "model_parameters": {"temperature": 0.2, "max_tokens": 800},
            "category": "governance",
            "tags": ["review", "compliance", "baseline"],
            "usage_count": 0,
            "is_active": True,
            "is_system": True,
            "created_by": "system",
            "created_at": now,
            "updated_at": now,
        },
        {
            "persona_id": uuid.UUID("1a9a0181-6f4a-4d5d-8870-1a7d71aa5c5a"),
            "name": "Signal Notifier",
            "description": "Monitors NATS subjects for SLA breaches and dispatches notifications to stakeholders.",
            "system_prompt": (
                "Listen for escalation subjects and time-bound triggers. Craft concise alerts that include"
                " affected owners, impact summary, and the next recommended action. Escalate to humans"
                " when automatic remediation fails."
            ),
            "allowed_tools": ["notifications"],
            "default_provider": "openai",
            "default_model": "gpt-4o-mini",
            "model_parameters": {"temperature": 0.2, "max_tokens": 400},
            "category": "operations",
            "tags": ["notifier", "baseline"],
            "usage_count": 0,
            "is_active": True,
            "is_system": True,
            "created_by": "system",
            "created_at": now,
            "updated_at": now,
        },
    ]


def upgrade() -> None:
    bind = op.get_bind()
    agent_personas = sa.table(
        "agent_personas",
        sa.column("persona_id", postgresql.UUID(as_uuid=True)),
        sa.column("name", sa.String(length=255)),
        sa.column("description", sa.Text),
        sa.column("system_prompt", sa.Text),
        sa.column("allowed_tools", postgresql.ARRAY(sa.String())),
        sa.column("default_provider", sa.String(length=50)),
        sa.column("default_model", sa.String(length=100)),
        sa.column("model_parameters", postgresql.JSONB),
        sa.column("category", sa.String(length=100)),
        sa.column("tags", postgresql.ARRAY(sa.String())),
        sa.column("usage_count", sa.Integer),
        sa.column("is_active", sa.Boolean),
        sa.column("is_system", sa.Boolean),
        sa.column("created_by", sa.String(length=255)),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )

    for persona in _baseline_personas():
        insert_stmt = postgresql.insert(agent_personas).values(**persona)
        insert_stmt = insert_stmt.on_conflict_do_nothing(index_elements=["persona_id"])
        bind.execute(insert_stmt)


def downgrade() -> None:
    bind = op.get_bind()
    persona_ids = [p["persona_id"] for p in _baseline_personas()]
    bind.execute(
        sa.text("DELETE FROM agent_personas WHERE persona_id = ANY(:ids)")
        .bindparams(sa.bindparam("ids", value=persona_ids, type_=postgresql.ARRAY(postgresql.UUID(as_uuid=True))))
    )
