"""Service responsible for meta-agent persona generation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.logging import get_logger
from app.models.agent import AgentPersona
from app.schemas.meta import (
    GenerateMetaAgentsRequest,
    GenerateMetaAgentsResponse,
    GeneratedPersona,
    SafetyNotice,
    WorkflowRecommendation,
)
from app.schemas.swarm import SwarmEventPayload
from app.services.swarm_event_logger import log_swarm_event
from app.services.meta_agent_orchestrator import MetaAgentGenerationRepository

logger = get_logger(__name__)


@dataclass
class _PersonaTemplate:
    """Lightweight template used to craft deterministic persona drafts."""

    key: str
    name: str
    summary: str
    responsibilities: List[str]
    default_provider: str
    default_model: str
    recommended_tools: List[str]
    category: str


_FALLBACK_TEMPLATES: List[_PersonaTemplate] = [
    _PersonaTemplate(
        key="research",
        name="Signal Research Specialist",
        summary="Collects and synthesizes mission-critical signals into action-ready briefs.",
        responsibilities=[
            "Monitor NATS signal subjects for new data",
            "Correlate findings against success metrics",
            "Flag anomalies and risks for the coordinator",
        ],
        default_provider="openai",
        default_model="gpt-4o-mini",
        recommended_tools=["enhanced_web_search", "enhanced_file_system"],
        category="research",
    ),
    _PersonaTemplate(
        key="writer",
        name="Narrative Content Author",
        summary="Transforms findings and guardrails into stakeholder-ready narratives.",
        responsibilities=[
            "Draft cadence-based summaries",
            "Apply tone and compliance guidance",
            "Prepare deliverables for notification handoff",
        ],
        default_provider="anthropic",
        default_model="claude-3-haiku-20240307",
        recommended_tools=["write_text_file", "notifications"],
        category="content",
    ),
    _PersonaTemplate(
        key="coordinator",
        name="Orchestration Lead",
        summary="Routes work between specialists and ensures SLA compliance.",
        responsibilities=[
            "Evaluate upstream readiness signals",
            "Assign tasks to specialists based on load",
            "Escalate per lead charter instructions",
        ],
        default_provider="openai",
        default_model="gpt-4o-mini",
        recommended_tools=["notifications"],
        category="coordination",
    ),
    _PersonaTemplate(
        key="reviewer",
        name="Quality & Compliance Reviewer",
        summary="Validates outputs against guardrails and escalation rules before delivery.",
        responsibilities=[
            "Cross-check deliverables against guardrails",
            "Ensure escalation contact chain is documented",
            "Record approval status back onto NATS",
        ],
        default_provider="openai",
        default_model="gpt-4o-mini",
        recommended_tools=["notifications"],
        category="governance",
    ),
]


class MetaAgentService:
    """Generates persona drafts based on mission, lead, and rhythm context."""

    @classmethod
    async def generate_personas(cls, session: AsyncSession, request: GenerateMetaAgentsRequest) -> GenerateMetaAgentsResponse:
        logger.info(
            "meta_agent_generate",
            mission=request.mission.mission,
            workflow_template=request.rhythm.workflow_template,
            trigger_type=request.rhythm.trigger_type,
            guardrail_count=len(request.guardrails.user_rules) if request.guardrails else 0,
            team_id=request.team_context.team_id,
        )

        selected_templates = await cls._select_templates(session, request)
        personas = [
            cls._instantiate_persona(template, request)
            for template in selected_templates[: request.max_personas]
        ]

        workflow_recs = cls._build_workflow_recommendations(request)
        safety_notices = cls._build_safety_notices(request)

        response = GenerateMetaAgentsResponse(
            personas=personas,
            workflow_recommendations=workflow_recs,
            safety_notices=safety_notices,
        )

        await MetaAgentGenerationRepository.save_generation(session, request, response)

        highest_notice = next((notice for notice in safety_notices if notice.level in {"warning", "critical"}), None)
        severity = highest_notice.level if highest_notice else "info"

        log_swarm_event(
            SwarmEventPayload(
                event_id=int(datetime.utcnow().timestamp() * 1000),
                event_time=datetime.utcnow(),
                event_type="meta_agent_generation",
                severity=severity,
                mission_summary=request.mission.mission[:160],
                input_snapshot={
                    "workflow_template": request.rhythm.workflow_template,
                    "trigger_type": request.rhythm.trigger_type,
                    "team_id": request.team_context.team_id,
                    "nats_subject": request.team_context.nats_subject or '',
                },
                output_snapshot={
                    "generation_id": str(response.generation_id),
                    "persona_count": str(len(response.personas)),
                },
                guardrail_notes="; ".join(request.guardrails.user_rules) if request.guardrails else None,
                metadata={
                    "nats_prefix": request.rhythm.nats_channel_prefix,
                },
            )
        )

        return response

    @staticmethod
    async def _select_templates(session: AsyncSession, request: GenerateMetaAgentsRequest) -> List[_PersonaTemplate]:
        db_templates = await session.execute(
            select(AgentPersona).where(AgentPersona.is_active == True, AgentPersona.is_system == True)
        )
        personas = db_templates.scalars().all()

        candidate_templates: List[_PersonaTemplate] = []
        for persona in personas:
            key = persona.category.lower() if persona.category else str(persona.persona_id)
            if persona.description:
                responsibilities = [persona.description]
            else:
                responsibilities = [
                    "Execute according to persona system prompt and uphold guardrails before handing off outputs."
                ]
            candidate_templates.append(
                _PersonaTemplate(
                    key=key,
                    name=persona.name,
                    summary=persona.description or persona.system_prompt[:160],
                    responsibilities=responsibilities or [persona.system_prompt[:140]],
                    default_provider=persona.default_provider,
                    default_model=persona.default_model,
                    recommended_tools=persona.allowed_tools or [],
                    category=persona.category or 'general',
                )
            )

        keywords = f"{request.mission.mission} {request.mission.primary_outcome or ''}".lower()
        template_order: List[_PersonaTemplate] = []

        def find_template_by_category(category_keyword: str) -> _PersonaTemplate:
            for template in candidate_templates:
                if category_keyword in template.category.lower():
                    return template
            for template in _FALLBACK_TEMPLATES:
                if category_keyword == template.key:
                    return template
            return _FALLBACK_TEMPLATES[0]

        if any(term in keywords for term in ("report", "brief", "summary")):
            template_order.append(find_template_by_category('content'))
        if any(term in keywords for term in ("monitor", "signal", "risk", "alert")):
            template_order.append(find_template_by_category('research'))
        if request.rhythm.workflow_template in {"relay", "hub"}:
            template_order.append(find_template_by_category('coord'))
        template_order.append(find_template_by_category('govern'))

        # Ensure uniqueness while maintaining order
        seen = set()
        unique_templates: List[_PersonaTemplate] = []
        combined = template_order + candidate_templates + _FALLBACK_TEMPLATES
        for template in combined:
            if template.key not in seen:
                seen.add(template.key)
                unique_templates.append(template)
        return unique_templates

    @staticmethod
    def _instantiate_persona(template: _PersonaTemplate, request: GenerateMetaAgentsRequest) -> GeneratedPersona:
        guardrail_emphasis = request.guardrails.user_rules if request.guardrails else []
        cadence = request.mission.cadence.replace("_", " ")
        handoff_notes = request.rhythm.handoff_notes or "Follow baton-pass sequencing as defined in operating rhythm."
        prefix = (request.rhythm.nats_channel_prefix or request.team_context.nats_subject or 'team').lower()
        base_guardrails = [
            "Always enforce platform guardrails and reject tasks that conflict with compliance policies.",
            "Log significant decisions to the team channel to maintain traceability.",
        ]
        merged_guardrails = base_guardrails + guardrail_emphasis

        summary = template.summary
        if request.lead_charter.lead_role:
            summary = f"{template.summary} Partners closely with {request.lead_charter.lead_role}."

        input_expectations = [
            "Review the latest mission or user ask and confirm the goal in plain language before starting.",
            "Validate that required context and attachments are present; request clarification if inputs are incomplete.",
            "Reference guardrails and safety notices before engaging tools or external systems.",
        ]

        output_expectations = [
            f"Publish primary output to mycelis.teams.{prefix}.handoff.{template.category} (or designated subject).",
            "Cite or link supporting evidence so downstream agents or humans can audit decisions.",
            "If delivering to the user directly, include next-step recommendations and confidence level.",
        ]

        rejection_criteria = [
            "User input conflicts with mandatory guardrails or compliance obligations.",
            "Required upstream data is missing or failed validation checks.",
            "Tool access degraded or unavailable for the requested action.",
        ]

        security_requirements = [
            "Use only approved tools defined in the persona template; never invoke unlisted capabilities.",
            "Do not store or echo sensitive user data outside secured NATS subjects.",
            "Respect licensing tier restrictions when orchestrating other agents or connectors.",
        ]

        return GeneratedPersona(
            name=template.name,
            summary=summary,
            responsibilities=template.responsibilities,
            handoff_notes=f"{handoff_notes} Cadence: {cadence}.",
            recommended_tools=template.recommended_tools,
            default_provider=template.default_provider,
            default_model=template.default_model,
            guardrail_emphasis=merged_guardrails,
            category=template.category,
            confidence=0.82,
            input_expectations=input_expectations,
            output_expectations=output_expectations,
            rejection_criteria=rejection_criteria,
            security_requirements=security_requirements,
        )

    @staticmethod
    def _build_workflow_recommendations(request: GenerateMetaAgentsRequest) -> List[WorkflowRecommendation]:
        prefix = request.rhythm.nats_channel_prefix.lower()
        recommendations = [
            WorkflowRecommendation(
                subject=f"mycelis.teams.{prefix}.schedule.#",
                description="Scheduler emits cadence triggers for the coordinator persona.",
            ),
            WorkflowRecommendation(
                subject=f"mycelis.teams.{prefix}.handoff.*",
                description="Personas publish handoff payloads downstream following relay order.",
            ),
        ]

        if request.rhythm.trigger_type == "event":
            recommendations.append(
                WorkflowRecommendation(
                    subject=f"mycelis.teams.{prefix}.signals.*",
                    description="Upstream IoT or webhook signals land here before MCP chunking.",
                )
            )

        return recommendations

    @staticmethod
    def _build_safety_notices(request: GenerateMetaAgentsRequest) -> List[SafetyNotice]:
        notices: List[SafetyNotice] = []
        if request.guardrails and request.guardrails.user_rules:
            notices.append(
                SafetyNotice(
                    level="info",
                    message="User guardrails supplied; ensure reviewer persona enforces before launch.",
                )
            )
        if request.rhythm.trigger_type == "manual":
            notices.append(
                SafetyNotice(
                    level="warning",
                    message="Manual trigger selected. Document human launch checklist to avoid missed cadences.",
                )
            )
        return notices


def _find_template(key: str) -> _PersonaTemplate:
    for template in _FALLBACK_TEMPLATES:
        if template.key == key:
            return template
    raise ValueError(f"Unknown persona template key: {key}")
