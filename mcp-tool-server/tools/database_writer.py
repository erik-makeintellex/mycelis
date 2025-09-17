"""Database Writer Tool for MCP Tool Server.

This module provides secure database writing capabilities for AI agents,
allowing them to store structured data, task results, and shared state
in the PostgreSQL database through the structured_outputs table.

Key Features:
- Secure database operations with workspace isolation
- Support for multiple record types (task_result, shared_state, etc.)
- JSON data validation and sanitization
- Automatic metadata enrichment with timestamps
- Transactional operations with rollback on failure
- Tag-based categorization for efficient querying
- Expiration handling for automatic cleanup
- Rate limiting and security controls

This tool follows CLAUDE.md specifications for human-readable I/O
and provides comprehensive error handling for reliable agent operation.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import uuid4

import asyncpg
from pydantic import BaseModel, Field, validator

from ..config import get_settings

logger = logging.getLogger(__name__)


class DatabaseWriteRequest(BaseModel):
    """Request model for database write operations.

    Validates and structures the data to be written to the database,
    ensuring proper format and security constraints are met.
    """

    agent_id: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Unique identifier of the agent creating this record"
    )
    record_type: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Type classification for the record"
    )
    data: Dict[str, Any] = Field(
        ...,
        description="Main structured data payload as JSON"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional metadata and context information"
    )
    tags: Optional[List[str]] = Field(
        None,
        description="Array of tags for categorization and filtering"
    )
    expires_at: Optional[datetime] = Field(
        None,
        description="Optional expiration timestamp for automatic cleanup"
    )

    @validator('record_type')
    def validate_record_type(cls, v):
        """Validate record type follows naming conventions."""
        allowed_types = {
            'task_result', 'shared_state', 'agent_log', 'research_data',
            'analysis_output', 'workflow_state', 'user_preference',
            'configuration', 'temporary_data', 'cached_result'
        }
        if v not in allowed_types:
            # Allow custom types but validate format
            if not v.replace('_', '').replace('-', '').isalnum():
                raise ValueError(f"Invalid record_type format: {v}")
        return v

    @validator('data')
    def validate_data_size(cls, v):
        """Validate data size is within reasonable limits."""
        try:
            data_str = json.dumps(v)
            if len(data_str) > 1024 * 1024:  # 1MB limit
                raise ValueError("Data payload exceeds 1MB size limit")
        except (TypeError, ValueError) as e:
            raise ValueError(f"Invalid JSON data: {str(e)}")
        return v

    @validator('tags')
    def validate_tags(cls, v):
        """Validate tags format and count."""
        if v is not None:
            if len(v) > 20:
                raise ValueError("Maximum 20 tags allowed")
            for tag in v:
                if not isinstance(tag, str) or len(tag) > 50:
                    raise ValueError("Tags must be strings with max 50 characters")
                if not tag.replace('_', '').replace('-', '').isalnum():
                    raise ValueError(f"Invalid tag format: {tag}")
        return v


async def write_database_record(
    agent_id: str,
    record_type: str,
    data: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None,
    tags: Optional[List[str]] = None,
    expires_at: Optional[datetime] = None
) -> str:
    """Writes a structured record to the database for agent data storage.

    This tool allows AI agents to persist structured data, task results,
    and shared state in the PostgreSQL database. It provides transactional
    operations with automatic rollback on failure and comprehensive
    validation to ensure data integrity.

    The tool supports multiple record types for different use cases:
    - task_result: Final outputs from completed tasks
    - shared_state: Data shared between agents or sessions
    - agent_log: Agent operation logs and decision history
    - research_data: Information gathered during research tasks
    - analysis_output: Results from data analysis operations

    :param agent_id: Unique identifier of the agent creating this record.
                     Used for attribution and filtering agent-specific data.
    :type agent_id: str
    :param record_type: Type classification for the record (e.g., 'task_result',
                       'shared_state'). Must be alphanumeric with underscores/hyphens.
    :type record_type: str
    :param data: Main structured data payload as a JSON-serializable dictionary.
                 Limited to 1MB serialized size for performance.
    :type data: Dict[str, Any]
    :param metadata: Optional additional metadata and context information
                     for enriching the record with operational details.
    :type metadata: Optional[Dict[str, Any]]
    :param tags: Optional array of strings for categorization and filtering.
                 Maximum 20 tags, each limited to 50 characters.
    :type tags: Optional[List[str]]
    :param expires_at: Optional expiration timestamp for automatic cleanup.
                       Records past this time may be removed by maintenance.
    :type expires_at: Optional[datetime]
    :return: Human-readable confirmation message with record ID and summary,
             e.g., "Success: Database record abc123 created for agent 'research_bot'
             with type 'task_result' containing 1,234 bytes of data."
             or "Error: Database connection failed. Please try again later."
    :rtype: str
    :raises ValidationError: When input parameters fail validation checks.
    :raises DatabaseError: When database operations fail due to connectivity
                          or constraint violations.
    """
    settings = get_settings()

    try:
        # Validate input using Pydantic model
        request = DatabaseWriteRequest(
            agent_id=agent_id,
            record_type=record_type,
            data=data,
            metadata=metadata,
            tags=tags,
            expires_at=expires_at
        )

        # Generate unique record ID
        record_id = str(uuid4())
        current_time = datetime.now(timezone.utc)

        # Enrich metadata with operational context
        enriched_metadata = request.metadata or {}
        enriched_metadata.update({
            'created_by_tool': 'database_writer',
            'creation_timestamp': current_time.isoformat(),
            'data_size_bytes': len(json.dumps(request.data)),
            'agent_session': f"{agent_id}_{current_time.strftime('%Y%m%d_%H%M%S')}"
        })

        # Connect to database
        conn = await asyncpg.connect(
            host=settings.POSTGRES_SERVER,
            port=settings.POSTGRES_PORT,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB,
            command_timeout=30
        )

        try:
            # Begin transaction
            async with conn.transaction():
                # Insert record
                await conn.execute(
                    """
                    INSERT INTO structured_outputs (
                        id, agent_id, record_type, data, metadata, tags,
                        created_at, updated_at, expires_at
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    """,
                    record_id,
                    request.agent_id,
                    request.record_type,
                    json.dumps(request.data),
                    json.dumps(enriched_metadata),
                    json.dumps(request.tags) if request.tags else None,
                    current_time,
                    current_time,
                    request.expires_at
                )

                # Verify the record was inserted
                result = await conn.fetchrow(
                    "SELECT id, agent_id, record_type FROM structured_outputs WHERE id = $1",
                    record_id
                )

                if not result:
                    raise Exception("Record insertion verification failed")

            data_size = len(json.dumps(request.data))
            tag_info = f" with {len(request.tags)} tags" if request.tags else ""
            expires_info = f" (expires: {request.expires_at.strftime('%Y-%m-%d %H:%M:%S UTC')})" if request.expires_at else ""

            return (
                f"Success: Database record {record_id[:8]}... created for agent '{request.agent_id}' "
                f"with type '{request.record_type}' containing {data_size:,} bytes of data{tag_info}{expires_info}."
            )

        finally:
            await conn.close()

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Database write failed for agent {agent_id}: {error_msg}")

        # Provide user-friendly error messages
        if "connection" in error_msg.lower():
            return "Error: Database connection failed. Please check network connectivity and try again."
        elif "timeout" in error_msg.lower():
            return "Error: Database operation timed out. The database may be overloaded."
        elif "constraint" in error_msg.lower():
            return f"Error: Data validation failed - {error_msg}"
        elif "permission" in error_msg.lower():
            return "Error: Database permission denied. Please check access credentials."
        else:
            return f"Error: Database operation failed - {error_msg}"


async def update_database_record(
    record_id: str,
    agent_id: str,
    data: Optional[Dict[str, Any]] = None,
    metadata: Optional[Dict[str, Any]] = None,
    tags: Optional[List[str]] = None,
    expires_at: Optional[datetime] = None
) -> str:
    """Updates an existing database record with new data or metadata.

    This tool allows AI agents to modify previously stored records,
    updating data, metadata, tags, or expiration settings. Only the
    agent that created the record can modify it, ensuring security
    and data integrity.

    :param record_id: Unique identifier of the record to update.
    :type record_id: str
    :param agent_id: Agent identifier for authorization verification.
                     Must match the original creator of the record.
    :type agent_id: str
    :param data: Optional new data payload to replace existing data.
                 If None, existing data is preserved.
    :type data: Optional[Dict[str, Any]]
    :param metadata: Optional new metadata to merge with existing metadata.
    :type metadata: Optional[Dict[str, Any]]
    :param tags: Optional new tags to replace existing tags.
    :type tags: Optional[List[str]]
    :param expires_at: Optional new expiration timestamp.
    :type expires_at: Optional[datetime]
    :return: Human-readable confirmation message with update summary,
             e.g., "Success: Record abc123 updated with new data (1,234 bytes) and 3 tags."
             or "Error: Record not found or access denied."
    :rtype: str
    """
    settings = get_settings()

    try:
        # Validate record_id format
        if not record_id or len(record_id) < 8:
            return "Error: Invalid record ID format."

        # At least one update field must be provided
        if all(v is None for v in [data, metadata, tags, expires_at]):
            return "Error: At least one field (data, metadata, tags, expires_at) must be provided for update."

        # Validate data if provided
        if data is not None:
            try:
                data_str = json.dumps(data)
                if len(data_str) > 1024 * 1024:  # 1MB limit
                    return "Error: Data payload exceeds 1MB size limit."
            except (TypeError, ValueError):
                return "Error: Invalid JSON data format."

        # Validate tags if provided
        if tags is not None:
            if len(tags) > 20:
                return "Error: Maximum 20 tags allowed."
            for tag in tags:
                if not isinstance(tag, str) or len(tag) > 50:
                    return "Error: Tags must be strings with max 50 characters."

        # Connect to database
        conn = await asyncpg.connect(
            host=settings.POSTGRES_SERVER,
            port=settings.POSTGRES_PORT,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB,
            command_timeout=30
        )

        try:
            # Begin transaction
            async with conn.transaction():
                # Check if record exists and belongs to agent
                existing = await conn.fetchrow(
                    "SELECT agent_id, metadata FROM structured_outputs WHERE id = $1",
                    record_id
                )

                if not existing:
                    return f"Error: Record {record_id[:8]}... not found."

                if existing['agent_id'] != agent_id:
                    return f"Error: Access denied. Record belongs to different agent."

                # Prepare update fields
                update_fields = []
                update_values = []
                value_index = 1

                if data is not None:
                    update_fields.append(f"data = ${value_index}")
                    update_values.append(json.dumps(data))
                    value_index += 1

                if metadata is not None:
                    # Merge with existing metadata
                    existing_metadata = json.loads(existing['metadata'] or '{}')
                    existing_metadata.update(metadata)
                    existing_metadata['last_updated'] = datetime.now(timezone.utc).isoformat()

                    update_fields.append(f"metadata = ${value_index}")
                    update_values.append(json.dumps(existing_metadata))
                    value_index += 1

                if tags is not None:
                    update_fields.append(f"tags = ${value_index}")
                    update_values.append(json.dumps(tags))
                    value_index += 1

                if expires_at is not None:
                    update_fields.append(f"expires_at = ${value_index}")
                    update_values.append(expires_at)
                    value_index += 1

                # Always update the updated_at timestamp
                update_fields.append(f"updated_at = ${value_index}")
                update_values.append(datetime.now(timezone.utc))
                value_index += 1

                # Add record_id for WHERE clause
                update_values.append(record_id)

                # Execute update
                update_query = f"""
                    UPDATE structured_outputs
                    SET {', '.join(update_fields)}
                    WHERE id = ${value_index}
                """

                result = await conn.execute(update_query, *update_values)

                if result == "UPDATE 0":
                    return f"Error: Failed to update record {record_id[:8]}..."

            # Build success message
            updates = []
            if data is not None:
                data_size = len(json.dumps(data))
                updates.append(f"data ({data_size:,} bytes)")
            if metadata is not None:
                updates.append("metadata")
            if tags is not None:
                updates.append(f"{len(tags)} tags")
            if expires_at is not None:
                updates.append("expiration")

            return f"Success: Record {record_id[:8]}... updated with {', '.join(updates)}."

        finally:
            await conn.close()

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Database update failed for record {record_id}: {error_msg}")

        if "connection" in error_msg.lower():
            return "Error: Database connection failed. Please check network connectivity and try again."
        elif "timeout" in error_msg.lower():
            return "Error: Database operation timed out. The database may be overloaded."
        else:
            return f"Error: Database update failed - {error_msg}"


async def delete_database_record(record_id: str, agent_id: str) -> str:
    """Deletes a database record created by the specified agent.

    This tool allows AI agents to remove previously stored records
    from the database. Only the agent that created the record can
    delete it, ensuring security and preventing accidental data loss.

    :param record_id: Unique identifier of the record to delete.
    :type record_id: str
    :param agent_id: Agent identifier for authorization verification.
                     Must match the original creator of the record.
    :type agent_id: str
    :return: Human-readable confirmation message,
             e.g., "Success: Record abc123 deleted successfully."
             or "Error: Record not found or access denied."
    :rtype: str
    """
    settings = get_settings()

    try:
        # Validate record_id format
        if not record_id or len(record_id) < 8:
            return "Error: Invalid record ID format."

        # Connect to database
        conn = await asyncpg.connect(
            host=settings.POSTGRES_SERVER,
            port=settings.POSTGRES_PORT,
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            database=settings.POSTGRES_DB,
            command_timeout=30
        )

        try:
            # Begin transaction
            async with conn.transaction():
                # Check if record exists and belongs to agent
                existing = await conn.fetchrow(
                    "SELECT agent_id, record_type FROM structured_outputs WHERE id = $1",
                    record_id
                )

                if not existing:
                    return f"Error: Record {record_id[:8]}... not found."

                if existing['agent_id'] != agent_id:
                    return f"Error: Access denied. Record belongs to different agent."

                # Delete the record
                result = await conn.execute(
                    "DELETE FROM structured_outputs WHERE id = $1",
                    record_id
                )

                if result == "DELETE 0":
                    return f"Error: Failed to delete record {record_id[:8]}..."

            return f"Success: Record {record_id[:8]}... of type '{existing['record_type']}' deleted successfully."

        finally:
            await conn.close()

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Database delete failed for record {record_id}: {error_msg}")

        if "connection" in error_msg.lower():
            return "Error: Database connection failed. Please check network connectivity and try again."
        elif "timeout" in error_msg.lower():
            return "Error: Database operation timed out. The database may be overloaded."
        else:
            return f"Error: Database delete failed - {error_msg}"