"""Utility for logging agent swarm events with structured context."""

from __future__ import annotations

from app.core.logging import get_logger
from app.schemas.swarm import SwarmEventPayload

logger = get_logger("swarm")


def log_swarm_event(event: SwarmEventPayload) -> None:
    """Emit a structured log for swarm monitoring."""
    logger.info(
        "swarm_event",
        event_type=event.event_type,
        team_id=event.team_id,
        agent_id=event.agent_id,
        role=event.role,
        severity=event.severity,
        payload=event.dict(),
    )

