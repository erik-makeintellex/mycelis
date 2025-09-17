"""
Structured Outputs Model - Database schema for MCP Tool Server data storage.

This module defines the SQLAlchemy model for the structured_outputs table,
which stores structured data records created by AI agents for collaboration,
state management, and persistent information sharing within the MYCELIS platform.

The model supports flexible data storage with JSON fields, comprehensive
metadata tracking, and expiration management for automatic cleanup.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from uuid import uuid4

from sqlalchemy import Column, String, JSON, DateTime, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.core.database import Base


class StructuredOutput(Base):
    """Database model for structured data records stored by MCP Tool Server.
    
    This model represents structured data records that agents can store, retrieve,
    and share for collaboration and state management. Each record includes
    comprehensive metadata, tagging, and expiration capabilities.
    
    Key Features:
    - Flexible JSON data storage for any structured content
    - Agent ownership and type classification
    - Tagging system for categorization and filtering
    - Automatic timestamps for audit trails
    - Optional expiration for automatic cleanup
    - Comprehensive indexing for efficient queries
    
    The table is designed to support high-volume agent operations while
    maintaining data integrity and query performance.
    """
    
    __tablename__ = "structured_outputs"
    
    # Primary identifier
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        comment="Unique identifier for the structured output record"
    )
    
    # Agent and ownership information
    agent_id = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Unique identifier of the agent that created this record"
    )
    
    # Record classification
    record_type = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Type classification for the record (e.g., task_result, shared_state)"
    )
    
    # Main data payload
    data = Column(
        JSON,
        nullable=False,
        comment="Main structured data payload as JSON"
    )
    
    # Additional metadata
    record_metadata = Column(
        JSON,
        nullable=True,
        default=dict,
        comment="Additional metadata and context information as JSON"
    )
    
    # Tagging system
    tags = Column(
        JSON,
        nullable=True,
        default=list,
        comment="Array of tags for categorization and filtering"
    )
    
    # Timestamp tracking
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        comment="Timestamp when the record was created"
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        comment="Timestamp when the record was last updated"
    )
    
    # Optional expiration
    expires_at = Column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
        comment="Optional expiration timestamp for automatic cleanup"
    )
    
    # Database indexes for efficient queries
    __table_args__ = (
        # Composite indexes for common query patterns
        Index('ix_structured_outputs_agent_type', 'agent_id', 'record_type'),
        Index('ix_structured_outputs_type_created', 'record_type', 'created_at'),
        Index('ix_structured_outputs_expires_created', 'expires_at', 'created_at'),
        
        # GIN index for JSON data queries (PostgreSQL specific)
        Index('ix_structured_outputs_data_gin', 'data', postgresql_using='gin'),
        Index('ix_structured_outputs_tags_gin', 'tags', postgresql_using='gin'),
        Index('ix_structured_outputs_metadata_gin', 'record_metadata', postgresql_using='gin'),
    )
    
    def __repr__(self) -> str:
        """String representation of the structured output record."""
        return (
            f"<StructuredOutput(id={self.id}, agent_id='{self.agent_id}', "
            f"record_type='{self.record_type}', created_at={self.created_at})>"
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the record to a dictionary representation.
        
        Returns a dictionary representation of the record suitable for
        JSON serialization and API responses. Includes all fields with
        proper type conversion.
        
        :return: Dictionary representation of the record
        :rtype: Dict[str, Any]
        """
        return {
            "id": str(self.id),
            "agent_id": self.agent_id,
            "record_type": self.record_type,
            "data": self.data,
            "metadata": self.record_metadata or {},
            "tags": self.tags or [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
        }
    
    def is_expired(self) -> bool:
        """Check if the record has expired based on expires_at timestamp.
        
        Returns True if the record has an expires_at timestamp that is
        in the past, False otherwise. Records without expiration never expire.
        
        :return: True if record is expired, False otherwise
        :rtype: bool
        """
        if self.expires_at is None:
            return False
        
        return datetime.now(timezone.utc) > self.expires_at
    
    @classmethod
    def get_by_agent_and_type(
        cls,
        session,
        agent_id: str,
        record_type: str,
        include_expired: bool = False
    ):
        """Get all records for a specific agent and record type.
        
        Returns a query object for records matching the specified agent
        and record type, with optional inclusion of expired records.
        
        :param session: Database session for the query
        :param agent_id: Agent identifier to filter by
        :type agent_id: str
        :param record_type: Record type to filter by
        :type record_type: str
        :param include_expired: Whether to include expired records
        :type include_expired: bool
        :return: SQLAlchemy query object
        """
        query = session.query(cls).filter(
            cls.agent_id == agent_id,
            cls.record_type == record_type
        )
        
        if not include_expired:
            current_time = datetime.now(timezone.utc)
            query = query.filter(
                (cls.expires_at.is_(None)) | (cls.expires_at > current_time)
            )
        
        return query.order_by(cls.created_at.desc())
    
    @classmethod
    def get_by_tags(
        cls,
        session,
        tags: List[str],
        include_expired: bool = False
    ):
        """Get all records that contain all specified tags.
        
        Returns a query object for records that contain all of the
        specified tags (AND operation), with optional inclusion of expired records.
        
        :param session: Database session for the query
        :param tags: List of tags that records must contain
        :type tags: List[str]
        :param include_expired: Whether to include expired records
        :type include_expired: bool
        :return: SQLAlchemy query object
        """
        query = session.query(cls)
        
        # Add tag filters - PostgreSQL JSON contains operations
        for tag in tags:
            query = query.filter(cls.tags.contains([tag]))
        
        if not include_expired:
            current_time = datetime.now(timezone.utc)
            query = query.filter(
                (cls.expires_at.is_(None)) | (cls.expires_at > current_time)
            )
        
        return query.order_by(cls.created_at.desc())
    
    @classmethod
    def cleanup_expired(cls, session) -> int:
        """Remove all expired records from the database.
        
        Deletes all records where expires_at is not null and is in the past.
        Returns the number of records that were deleted.
        
        :param session: Database session for the operation
        :return: Number of records deleted
        :rtype: int
        """
        current_time = datetime.now(timezone.utc)
        
        expired_query = session.query(cls).filter(
            cls.expires_at.isnot(None),
            cls.expires_at <= current_time
        )
        
        count = expired_query.count()
        expired_query.delete(synchronize_session=False)
        
        return count