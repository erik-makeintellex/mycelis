"""Meta-agent orchestration endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.core.database import get_session
from app.schemas.meta import GenerateMetaAgentsRequest, GenerateMetaAgentsResponse
from app.services.meta_agent_service import MetaAgentService
from app.services.meta_agent_orchestrator import MetaAgentGenerationRepository

logger = get_logger(__name__)

router = APIRouter(prefix="/meta/agents", tags=["meta-agents"])


@router.post(
    "/generate",
    response_model=GenerateMetaAgentsResponse,
    summary="Generate persona drafts via meta agent",
    description="Creates persona recommendations based on mission, lead charter, and operating rhythm data.",
)
async def generate_meta_agents(
    request: GenerateMetaAgentsRequest,
    session: AsyncSession = Depends(get_session),
) -> GenerateMetaAgentsResponse:
    """Invoke the meta-agent service to craft persona drafts."""
    try:
        return await MetaAgentService.generate_personas(session, request)
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("meta_agent_generation_failed", error=str(exc))
        raise HTTPException(status_code=500, detail="Failed to generate persona drafts") from exc


@router.get(
    "/generations",
    response_model=list[GenerateMetaAgentsResponse],
    summary="List meta-agent generations",
    description="Retrieve previously generated persona drafts for a team.",
)
async def list_meta_agent_generations(
    team_id: str,
    session: AsyncSession = Depends(get_session),
) -> list[GenerateMetaAgentsResponse]:
    try:
        return await MetaAgentGenerationRepository.list_generations(session, team_id)
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("meta_agent_list_failed", error=str(exc))
        raise HTTPException(status_code=500, detail="Failed to list meta agent generations") from exc
