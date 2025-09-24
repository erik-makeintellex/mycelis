"""Pydantic schemas for meta-agent persona generation."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, root_validator


class MissionContext(BaseModel):
    """High-level mission definition collected from the wizard."""

    mission: str = Field(..., min_length=3, description="Primary mission statement")
    primary_outcome: Optional[str] = Field(None, description="Desired deliverable per run")
    cadence: str = Field(..., description="Selected cadence option")
    success_metrics: List[str] = Field(default_factory=list, description="Key metrics to track")
    stakeholders: List[str] = Field(default_factory=list, description="Stakeholder names or groups")


class LeadCharterContext(BaseModel):
    """Context about the team lead responsibilities."""

    lead_role: Optional[str] = Field(None, description="Lead title or role name")
    responsibilities: Optional[str] = Field(None, description="Summary of lead duties")
    reporting_format: Optional[str] = Field(None, description="Preferred reporting output")
    reporting_cadence: Optional[str] = Field(None, description="How often the lead reports")
    escalation_path: Optional[str] = Field(None, description="Escalation instructions")
    communication_channels: List[str] = Field(default_factory=list, description="Channels the lead uses")


class RhythmContext(BaseModel):
    """Operating rhythm data used to shape meta-agent routing."""

    workflow_template: str = Field(..., description="Relay, pods, hub, or custom")
    trigger_type: str = Field(..., description="Trigger mechanism (cron, event, manual)")
    nats_channel_prefix: str = Field(..., min_length=3, description="NATS subject prefix")
    routing_hint: Optional[str] = Field(None, description="Additional routing instructions")
    readiness_notes: Optional[str] = Field(None, description="Readiness checklist notes")
    handoff_notes: Optional[str] = Field(None, description="Handoff expectations between agents")


class GuardrailContext(BaseModel):
    """Optional user-provided guardrail guidance."""

    user_rules: List[str] = Field(default_factory=list, description="User-authored guardrail statements")
    compliance_notes: Optional[str] = Field(None, description="Additional compliance clarifications")


class TeamContext(BaseModel):
    """Information about the team requesting generation."""

    team_id: str = Field(..., description="Identifier for the team or draft team")
    nats_subject: Optional[str] = Field(None, description="Primary NATS subject monitored for team coordination")
    user_prompt: Optional[str] = Field(None, description="Additional user-provided context for generation")


class GenerateMetaAgentsRequest(BaseModel):
    """Request payload for the meta-agent persona generator."""

    mission: MissionContext
    lead_charter: LeadCharterContext
    rhythm: RhythmContext
    guardrails: Optional[GuardrailContext] = None
    max_personas: int = Field(4, ge=1, le=8, description="Maximum personas to propose")
    team_context: TeamContext


class GeneratedPersona(BaseModel):
    """Persona draft produced by the meta-agent."""

    draft_id: UUID = Field(default_factory=uuid4)
    name: str
    summary: str
    responsibilities: List[str]
    handoff_notes: str
    recommended_tools: List[str]
    default_provider: str
    default_model: str
    guardrail_emphasis: List[str]
    category: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    input_expectations: List[str]
    output_expectations: List[str]
    rejection_criteria: List[str]
    security_requirements: List[str]
    adoption_metadata: Optional[dict] = Field(default_factory=dict)


class WorkflowRecommendation(BaseModel):
    """Suggested routing or orchestration note."""

    subject: str
    description: str


class SafetyNotice(BaseModel):
    """Safety or compliance surfaced by the meta-agent."""

    level: str = Field(..., description="info, warning, or critical")
    message: str


class GenerateMetaAgentsResponse(BaseModel):
    """Meta-agent generation response."""

    generation_id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    personas: List[GeneratedPersona]
    workflow_recommendations: List[WorkflowRecommendation]
    safety_notices: List[SafetyNotice] = Field(default_factory=list)
    team_context: TeamContext

    @root_validator(pre=True)
    def _ensure_lists(cls, values: dict) -> dict:
        values.setdefault("workflow_recommendations", [])
        values.setdefault("safety_notices", [])
        return values
