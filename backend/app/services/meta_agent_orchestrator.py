"""Persistence layer for meta-agent generation results."""

from __future__ import annotations

import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.meta_agent_generation import MetaAgentGeneration
from app.schemas.meta import GenerateMetaAgentsRequest, GenerateMetaAgentsResponse


class MetaAgentGenerationRepository:
    """Stores generated persona sets for auditing and follow-up."""

    @staticmethod
    async def save_generation(
        session: AsyncSession,
        request: GenerateMetaAgentsRequest,
        response: GenerateMetaAgentsResponse,
    ) -> None:
        generation = MetaAgentGeneration(
            generation_id=response.generation_id,
            team_id=request.team_context.team_id,
            nats_subject=request.team_context.nats_subject,
            mission_snapshot=request.mission.mission[:500],
            payload=json.loads(response.json()),
        )
        session.add(generation)
        await session.flush()

    @staticmethod
    async def list_generations(session: AsyncSession, team_id: str) -> list[GenerateMetaAgentsResponse]:
        result = await session.execute(
            select(MetaAgentGeneration)
            .where(MetaAgentGeneration.team_id == team_id)
            .order_by(MetaAgentGeneration.created_at.desc())
        )
        generations = result.scalars().all()
        responses: list[GenerateMetaAgentsResponse] = []
        for generation in generations:
            responses.append(GenerateMetaAgentsResponse.parse_obj(generation.payload))
        return responses
