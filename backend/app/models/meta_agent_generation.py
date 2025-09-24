"""Meta agent generation persistence model."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func

from app.core.database import Base


class MetaAgentGeneration(Base):
    __tablename__ = 'meta_agent_generations'

    generation_id = Column(UUID(as_uuid=True), primary_key=True)
    team_id = Column(String(255), nullable=False, index=True)
    nats_subject = Column(String(255), nullable=True)
    mission_snapshot = Column(Text, nullable=True)
    payload = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            'generation_id': str(self.generation_id),
            'team_id': self.team_id,
            'nats_subject': self.nats_subject,
            'mission_snapshot': self.mission_snapshot,
            'payload': self.payload,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

