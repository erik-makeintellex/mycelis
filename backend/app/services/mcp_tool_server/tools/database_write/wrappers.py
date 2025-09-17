"""
Database Write Tool Wrapper Functions for MYCELIS Platform.

MCP Tool Server interface functions that provide simplified access to
database write operations for AI agents. These functions handle session
management and parameter parsing automatically.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional

from app.core.database import db_manager
from .main import DatabaseWriteTools


async def store_database_record(
    agent_id: str,
    record_type: str,
    data: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None,
    tags: Optional[List[str]] = None,
    expires_at: Optional[str] = None
) -> str:
    """
    Store structured data record for agent collaboration and state management.

    This tool enables agents to store structured data in the database for
    collaboration, state sharing, and persistent information management.
    All data is validated, secured, and includes comprehensive audit logging.

    :param agent_id: Unique identifier of the agent storing the record
    :type agent_id: str
    :param record_type: Type classification for the record (e.g., "task_result", "shared_state")
    :type record_type: str
    :param data: Structured data payload to store (must be JSON serializable)
    :type data: Dict[str, Any]
    :param metadata: Optional additional metadata for the record
    :type metadata: Optional[Dict[str, Any]]
    :param tags: Optional tags for categorization and filtering
    :type tags: Optional[List[str]]
    :param expires_at: Optional expiration timestamp in ISO format for automatic cleanup
    :type expires_at: Optional[str]
    :return: JSON string with operation result and record ID
    :rtype: str
    :raises ValueError: For invalid parameters or data validation failures
    :raises RuntimeError: For database operation failures
    """
    db_tools = DatabaseWriteTools()

    # Parse expiration timestamp if provided
    expires_dt = None
    if expires_at:
        try:
            expires_dt = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
        except ValueError:
            return json.dumps({
                "success": False,
                "error": "Invalid expires_at format. Use ISO format like '2024-01-01T00:00:00Z'"
            }, indent=2)

    async with db_manager.get_session() as session:
        return await db_tools.store_record(
            agent_id=agent_id,
            record_type=record_type,
            data=data,
            session=session,
            metadata=metadata,
            tags=tags,
            expires_at=expires_dt
        )


async def update_database_record(
    record_id: str,
    data: Optional[Dict[str, Any]] = None,
    metadata: Optional[Dict[str, Any]] = None,
    tags: Optional[List[str]] = None,
    expires_at: Optional[str] = None
) -> str:
    """
    Update an existing database record with new data or metadata.

    This tool enables agents to modify existing records by updating specific
    fields while preserving others. Includes validation, security checks,
    and comprehensive audit logging for all modifications.

    :param record_id: Unique identifier of the record to update
    :type record_id: str
    :param data: Optional new data payload (completely replaces existing data)
    :type data: Optional[Dict[str, Any]]
    :param metadata: Optional new metadata (completely replaces existing metadata)
    :type metadata: Optional[Dict[str, Any]]
    :param tags: Optional new tags (completely replaces existing tags)
    :type tags: Optional[List[str]]
    :param expires_at: Optional new expiration timestamp in ISO format
    :type expires_at: Optional[str]
    :return: JSON string with operation result
    :rtype: str
    :raises ValueError: For invalid parameters or record not found
    :raises RuntimeError: For database operation failures
    """
    db_tools = DatabaseWriteTools()

    # Parse expiration timestamp if provided
    expires_dt = None
    if expires_at:
        try:
            expires_dt = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
        except ValueError:
            return json.dumps({
                "success": False,
                "error": "Invalid expires_at format. Use ISO format like '2024-01-01T00:00:00Z'"
            }, indent=2)

    async with db_manager.get_session() as session:
        return await db_tools.update_record(
            record_id=record_id,
            session=session,
            data=data,
            metadata=metadata,
            tags=tags,
            expires_at=expires_dt
        )


async def delete_database_record(record_id: str) -> str:
    """
    Delete a database record by its unique identifier.

    This tool enables agents to permanently remove records from the database.
    The operation includes proper validation and audit logging. This action
    cannot be undone, so use with caution.

    :param record_id: Unique identifier of the record to delete
    :type record_id: str
    :return: JSON string with operation result
    :rtype: str
    :raises ValueError: For invalid record ID
    :raises RuntimeError: For database operation failures
    """
    db_tools = DatabaseWriteTools()

    async with db_manager.get_session() as session:
        return await db_tools.delete_record(record_id=record_id, session=session)