"""
NATS Messaging Schemas
Pydantic models for type-safe agent communication over NATS
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any
from datetime import datetime, timezone
from uuid import UUID

# --- Base Message Envelope ---

class MessageEnvelope(BaseModel):
    """Standard envelope for all NATS messages"""
    message_id: str = Field(..., description="UUID v4 identifier")
    timestamp: datetime = Field(..., description="ISO-8601 timestamp")
    sender_id: str = Field(..., description="Agent identifier")
    message_type: str = Field(..., description="Message type discriminator")
    payload: Dict[str, Any] = Field(..., description="Message payload")

# --- Agent Communication Schemas ---

class IntroduceMessage(BaseModel):
    """Agent introduction message"""
    agent_id: str
    role: str
    current_task: str
    collaboration_needs: Optional[List[str]] = None
    available_capabilities: List[str]
    estimated_timeline: str

class StatusUpdateMessage(BaseModel):
    """Agent status update message"""
    task_name: str
    current_status: Literal["in_progress", "blocked", "complete", "review_needed"]
    percent_complete: int = Field(..., ge=0, le=100)
    summary: str
    blocker_description: Optional[str] = None
    next_steps: Optional[List[str]] = None
    collaboration_requests: Optional[List[Dict[str, Any]]] = None

class CollaborationRequest(BaseModel):
    """Request for agent collaboration"""
    collaboration_type: Literal["parallel_work", "sequential_dependency", "expert_consultation"]
    description: str
    estimated_effort: str
    skills_needed: List[str]

class WorkRequestMessage(BaseModel):
    """Work request message between agents"""
    requesting_agent: str
    target_agent: Optional[str] = None  # None for broadcast
    request_type: Literal["collaboration", "review", "handoff", "consultation"]
    task_description: str
    priority: Literal["low", "medium", "high", "critical"]
    deadline: Optional[str] = None
    dependencies: Optional[List[str]] = None

class AcceptanceCriteria(BaseModel):
    """Acceptance criteria for quality reviews"""
    criteria_id: str
    description: str
    validation_method: str
    success_criteria: str

class ReviewRequestMessage(BaseModel):
    """Quality review request message"""
    artifact_id: str
    review_type: Literal["code_review", "ui_review", "integration_test", "requirement_check"]
    reviewer_requirements: List[str]
    context: str
    acceptance_criteria: List[AcceptanceCriteria]

class ReviewResponseMessage(BaseModel):
    """Quality review response message"""
    request_id: str
    reviewer_id: str
    review_status: Literal["approved", "rejected", "conditional_approval"]
    feedback: str
    issues_found: Optional[List[Dict[str, Any]]] = None
    recommendations: Optional[List[str]] = None

# --- Architect Coordination Schemas ---

class DecisionOption(BaseModel):
    """Option for architectural decisions"""
    option_id: str
    description: str
    pros: List[str]
    cons: List[str]
    effort_estimate: str
    risk_level: Literal["low", "medium", "high"]

class EscalateDecisionMessage(BaseModel):
    """Decision escalation to architect"""
    decision_type: Literal["technical_approach", "requirement_clarification", "resource_allocation", "timeline_adjustment"]
    context: str
    options_considered: List[DecisionOption]
    agent_recommendations: List[str]
    impact_assessment: str

class AgentStatusSummary(BaseModel):
    """Summary of agent status for progress reports"""
    agent_id: str
    role: str
    current_task: str
    completion_percentage: int
    status: Literal["active", "blocked", "idle", "complete"]
    last_update: datetime

class Blocker(BaseModel):
    """Blocker information for progress reports"""
    blocker_id: str
    description: str
    impact_level: Literal["low", "medium", "high", "critical"]
    affected_agents: List[str]
    estimated_resolution_time: Optional[str] = None

class RiskAssessment(BaseModel):
    """Risk assessment for progress reports"""
    risk_id: str
    description: str
    probability: Literal["low", "medium", "high"]
    impact: Literal["low", "medium", "high"]
    mitigation_strategy: str

class ProgressReportMessage(BaseModel):
    """Overall progress report from architect"""
    overall_completion: int = Field(..., ge=0, le=100)
    agent_status_summary: List[AgentStatusSummary]
    blockers: List[Blocker]
    risk_assessment: List[RiskAssessment]
    timeline_projection: str

# --- Agent Lifecycle Schemas ---

class SpawnAgentMessage(BaseModel):
    """Request to spawn a new agent"""
    agent_type: Literal["role_based", "task_specialized"]
    specialization: str
    initial_task: str
    required_capabilities: List[str]
    collaboration_requirements: Optional[List[str]] = None
    priority: Literal["low", "medium", "high", "critical"] = "medium"

class AgentReadyMessage(BaseModel):
    """Agent ready notification"""
    agent_id: str
    agent_type: str
    specialization: str
    available_capabilities: List[str]
    max_concurrent_tasks: int = 1
    status: Literal["ready", "busy", "offline"] = "ready"

# --- Work Handoff Schemas ---

class ArtifactMetadata(BaseModel):
    """Metadata for work artifacts"""
    artifact_id: str
    artifact_type: str
    file_paths: List[str]
    documentation_links: Optional[List[str]] = None
    test_coverage: Optional[float] = None
    performance_metrics: Optional[Dict[str, Any]] = None

class WorkHandoffMessage(BaseModel):
    """Work handoff between agents"""
    source_agent_id: str
    target_agent_id: str
    task_completed: str
    artifacts: List[ArtifactMetadata]
    completion_notes: str
    next_steps: Optional[List[str]] = None
    integration_requirements: Optional[List[str]] = None

# --- Message Type Registry ---

MESSAGE_TYPE_MAP = {
    "INTRODUCE": IntroduceMessage,
    "STATUS_UPDATE": StatusUpdateMessage,
    "WORK_REQUEST": WorkRequestMessage,
    "REVIEW_REQUEST": ReviewRequestMessage,
    "REVIEW_RESPONSE": ReviewResponseMessage,
    "ESCALATE_DECISION": EscalateDecisionMessage,
    "PROGRESS_REPORT": ProgressReportMessage,
    "SPAWN_AGENT": SpawnAgentMessage,
    "AGENT_READY": AgentReadyMessage,
    "WORK_HANDOFF": WorkHandoffMessage,
}

def parse_message(envelope: MessageEnvelope) -> BaseModel:
    """Parse message envelope into typed message"""
    message_class = MESSAGE_TYPE_MAP.get(envelope.message_type)
    if not message_class:
        raise ValueError(f"Unknown message type: {envelope.message_type}")

    return message_class(**envelope.payload)

def create_envelope(sender_id: str, message_type: str, payload: BaseModel) -> MessageEnvelope:
    """Create message envelope from typed message"""
    from uuid import uuid4

    return MessageEnvelope(
        message_id=str(uuid4()),
        timestamp=datetime.now(timezone.utc),
        sender_id=sender_id,
        message_type=message_type,
        payload=payload.model_dump()
    )