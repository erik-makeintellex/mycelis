"""Schemas for logging and monitoring agent swarm activity."""

from __future__ import annotations

from datetime import datetime
from typing import Optional, Dict

from pydantic import BaseModel, Field


class SwarmEventPayload(BaseModel):
    """Structured payload for agent swarm events."""

    event_id: int
    event_time: datetime
    event_type: str = Field(..., description="Lifecycle, escalation, rejection, task_update, heartbeat")
    team_id: Optional[str] = Field(None, description="Team identifier this event belongs to")
    agent_id: Optional[str] = Field(None, description="Persona or agent identifier if applicable")
    role: Optional[str] = Field(None, description="Agent role at time of event")
    mission_summary: Optional[str] = Field(None, description="Current mission slice")
    input_snapshot: Optional[Dict[str, str]] = Field(None, description="Key input fields or user prompts")
    output_snapshot: Optional[Dict[str, str]] = Field(None, description="Primary output fields or NATS subjects")
    guardrail_notes: Optional[str] = Field(None, description="Guardrail context or violation details")
    severity: str = Field('info', description="info, warning, error")
    metadata: Dict[str, str] = Field(default_factory=dict)

