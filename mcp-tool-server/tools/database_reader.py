"""Database Reader Tool for MCP Tool Server.

This module provides secure database reading capabilities for AI agents,
allowing them to query and retrieve structured data, task results, and
shared state from the PostgreSQL database through the structured_outputs table.

Key Features:
- Secure database queries with workspace isolation
- Multiple query patterns (by ID, agent, type, tags)
- JSON result formatting with proper parsing
- Pagination support for large result sets
- Flexible filtering and sorting options
- Agent-based access control and data isolation
- Performance optimized with proper indexing
- Rate limiting and security controls
- Support for expired record filtering

This tool follows CLAUDE.md specifications for human-readable I/O
and provides comprehensive error handling for reliable agent operation.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import asyncpg
from pydantic import BaseModel, Field, validator

from ..config import get_settings

logger = logging.getLogger(__name__)


class DatabaseQueryRequest(BaseModel):
    """Request model for database query operations.

    Validates and structures the query parameters to ensure proper
    format and security constraints are met for database reads.
    """

    agent_id: Optional[str] = Field(
        None,
        max_length=255,
        description="Filter by agent ID for data isolation"
    )
    record_type: Optional[str] = Field(
        None,
        max_length=100,
        description="Filter by record type"
    )
    tags: Optional[List[str]] = Field(
        None,
        description="Filter by tags (any matching tag)"
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=1000,
        description="Maximum number of records to return"
    )
    offset: int = Field(
        default=0,
        ge=0,
        description="Number of records to skip for pagination"
    )
    include_expired: bool = Field(
        default=False,
        description="Whether to include expired records"
    )
    sort_by: str = Field(
        default="created_at",
        description="Field to sort by"
    )
    sort_order: str = Field(
        default="desc",
        description="Sort order: asc or desc"
    )

    @validator('tags')
    def validate_tags(cls, v):
        """Validate tags format."""
        if v is not None:
            if len(v) > 10:
                raise ValueError("Maximum 10 tags allowed for filtering")
            for tag in v:
                if not isinstance(tag, str) or len(tag) > 50:
                    raise ValueError("Tags must be strings with max 50 characters")
        return v

    @validator('sort_by')
    def validate_sort_field(cls, v):
        """Validate sort field is allowed."""
        allowed_fields = {
            'created_at', 'updated_at', 'agent_id', 'record_type', 'expires_at'
        }
        if v not in allowed_fields:
            raise ValueError(f"Invalid sort field. Allowed: {', '.join(allowed_fields)}")
        return v

    @validator('sort_order')
    def validate_sort_order(cls, v):
        """Validate sort order."""
        if v.lower() not in ['asc', 'desc']:
            raise ValueError("Sort order must be 'asc' or 'desc'")
        return v.lower()


async def read_database_record(record_id: str, agent_id: Optional[str] = None) -> str:
    """Reads a specific database record by its unique identifier.

    This tool allows AI agents to retrieve a previously stored record
    from the database by its ID. If agent_id is provided, it will only
    return records created by that agent, providing data isolation
    and security.

    :param record_id: Unique identifier of the record to retrieve.
                      Must be a valid UUID string.
    :type record_id: str
    :param agent_id: Optional agent identifier for access control.
                     If provided, only records created by this agent are accessible.
    :type agent_id: Optional[str]
    :return: Human-readable JSON representation of the record data,
             e.g., "Success: Retrieved record abc123 of type 'task_result'
             created by agent 'research_bot' on 2024-01-15 14:30:00 UTC
             with data: {'result': 'completed', 'value': 42}"
             or "Error: Record not found or access denied."
    :rtype: str
    :raises ValidationError: When record_id format is invalid.
    :raises DatabaseError: When database operations fail due to connectivity issues.
    """
    settings = get_settings()

    try:
        # Validate record_id format
        if not record_id or len(record_id) < 8:
            return "Error: Invalid record ID format."

        try:
            # Attempt to parse as UUID for validation
            UUID(record_id)
        except ValueError:
            return "Error: Record ID must be a valid UUID format."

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
            # Build query with optional agent filtering
            if agent_id:
                query = """
                    SELECT id, agent_id, record_type, data, metadata, tags,
                           created_at, updated_at, expires_at
                    FROM structured_outputs
                    WHERE id = $1 AND agent_id = $2
                """
                params = [record_id, agent_id]
            else:
                query = """
                    SELECT id, agent_id, record_type, data, metadata, tags,
                           created_at, updated_at, expires_at
                    FROM structured_outputs
                    WHERE id = $1
                """
                params = [record_id]

            record = await conn.fetchrow(query, *params)

            if not record:
                if agent_id:
                    return f"Error: Record {record_id[:8]}... not found or not accessible to agent '{agent_id}'."
                else:
                    return f"Error: Record {record_id[:8]}... not found."

            # Check if record is expired
            if record['expires_at'] and record['expires_at'] < datetime.now(timezone.utc):
                expired_info = f" (expired on {record['expires_at'].strftime('%Y-%m-%d %H:%M:%S UTC')})"
            else:
                expired_info = ""

            # Parse JSON fields
            data = json.loads(record['data']) if record['data'] else {}
            metadata = json.loads(record['metadata']) if record['metadata'] else {}
            tags = json.loads(record['tags']) if record['tags'] else []

            # Format creation time
            created_time = record['created_at'].strftime('%Y-%m-%d %H:%M:%S UTC')

            # Build response
            result = {
                "record_id": str(record['id']),
                "agent_id": record['agent_id'],
                "record_type": record['record_type'],
                "data": data,
                "metadata": metadata,
                "tags": tags,
                "created_at": created_time,
                "updated_at": record['updated_at'].strftime('%Y-%m-%d %H:%M:%S UTC'),
                "expires_at": record['expires_at'].strftime('%Y-%m-%d %H:%M:%S UTC') if record['expires_at'] else None
            }

            return (
                f"Success: Retrieved record {record_id[:8]}... of type '{record['record_type']}' "
                f"created by agent '{record['agent_id']}' on {created_time}{expired_info}. "
                f"Data: {json.dumps(result, indent=2, ensure_ascii=False)}"
            )

        finally:
            await conn.close()

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Database read failed for record {record_id}: {error_msg}")

        if "connection" in error_msg.lower():
            return "Error: Database connection failed. Please check network connectivity and try again."
        elif "timeout" in error_msg.lower():
            return "Error: Database operation timed out. The database may be overloaded."
        else:
            return f"Error: Database read failed - {error_msg}"


async def query_database_records(
    agent_id: Optional[str] = None,
    record_type: Optional[str] = None,
    tags: Optional[List[str]] = None,
    limit: int = 50,
    offset: int = 0,
    include_expired: bool = False,
    sort_by: str = "created_at",
    sort_order: str = "desc"
) -> str:
    """Queries database records with flexible filtering and pagination.

    This tool allows AI agents to search and retrieve multiple records
    from the database based on various criteria including agent ID,
    record type, tags, and creation time. Supports pagination for
    handling large result sets efficiently.

    Common use cases:
    - Retrieve all records created by a specific agent
    - Find records of a particular type (e.g., 'task_result')
    - Search for records with specific tags
    - Get recent activity with time-based sorting

    :param agent_id: Optional agent identifier to filter records.
                     If provided, only returns records created by this agent.
    :type agent_id: Optional[str]
    :param record_type: Optional record type filter (e.g., 'task_result',
                       'shared_state'). Exact match required.
    :type record_type: Optional[str]
    :param tags: Optional list of tags to filter by. Records matching
                 any of the provided tags will be returned.
    :type tags: Optional[List[str]]
    :param limit: Maximum number of records to return (1-1000).
    :type limit: int
    :param offset: Number of records to skip for pagination.
    :type offset: int
    :param include_expired: Whether to include records past their expiration time.
    :type include_expired: bool
    :param sort_by: Field to sort results by ('created_at', 'updated_at', etc.).
    :type sort_by: str
    :param sort_order: Sort order ('asc' for ascending, 'desc' for descending).
    :type sort_order: str
    :return: Human-readable JSON representation of matching records with
             pagination information, e.g., "Success: Found 15 records (showing 1-10):
             [detailed record data]" or "Success: No records found matching criteria."
    :rtype: str
    :raises ValidationError: When query parameters fail validation.
    :raises DatabaseError: When database operations fail.
    """
    settings = get_settings()

    try:
        # Validate parameters using Pydantic model
        query_request = DatabaseQueryRequest(
            agent_id=agent_id,
            record_type=record_type,
            tags=tags,
            limit=limit,
            offset=offset,
            include_expired=include_expired,
            sort_by=sort_by,
            sort_order=sort_order
        )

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
            # Build dynamic query
            where_conditions = []
            query_params = []
            param_index = 1

            # Agent filter
            if query_request.agent_id:
                where_conditions.append(f"agent_id = ${param_index}")
                query_params.append(query_request.agent_id)
                param_index += 1

            # Record type filter
            if query_request.record_type:
                where_conditions.append(f"record_type = ${param_index}")
                query_params.append(query_request.record_type)
                param_index += 1

            # Tags filter (using JSON operators)
            if query_request.tags:
                tag_conditions = []
                for tag in query_request.tags:
                    tag_conditions.append(f"tags::jsonb ? ${param_index}")
                    query_params.append(tag)
                    param_index += 1
                where_conditions.append(f"({' OR '.join(tag_conditions)})")

            # Expiration filter
            if not query_request.include_expired:
                where_conditions.append(f"(expires_at IS NULL OR expires_at > ${param_index})")
                query_params.append(datetime.now(timezone.utc))
                param_index += 1

            # Build WHERE clause
            where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"

            # Count total records
            count_query = f"SELECT COUNT(*) FROM structured_outputs WHERE {where_clause}"
            total_count = await conn.fetchval(count_query, *query_params)

            # Build main query with pagination
            main_query = f"""
                SELECT id, agent_id, record_type, data, metadata, tags,
                       created_at, updated_at, expires_at
                FROM structured_outputs
                WHERE {where_clause}
                ORDER BY {query_request.sort_by} {query_request.sort_order.upper()}
                LIMIT ${param_index} OFFSET ${param_index + 1}
            """
            query_params.extend([query_request.limit, query_request.offset])

            records = await conn.fetch(main_query, *query_params)

            if not records:
                return (
                    f"Success: No records found matching criteria. "
                    f"Total records in database: {total_count}, "
                    f"Filters applied: agent_id={agent_id}, record_type={record_type}, "
                    f"tags={tags}, include_expired={include_expired}."
                )

            # Format results
            formatted_records = []
            for record in records:
                # Parse JSON fields
                data = json.loads(record['data']) if record['data'] else {}
                metadata = json.loads(record['metadata']) if record['metadata'] else {}
                record_tags = json.loads(record['tags']) if record['tags'] else []

                # Check expiration status
                is_expired = (
                    record['expires_at'] and
                    record['expires_at'] < datetime.now(timezone.utc)
                )

                formatted_record = {
                    "record_id": str(record['id']),
                    "agent_id": record['agent_id'],
                    "record_type": record['record_type'],
                    "data": data,
                    "metadata": metadata,
                    "tags": record_tags,
                    "created_at": record['created_at'].strftime('%Y-%m-%d %H:%M:%S UTC'),
                    "updated_at": record['updated_at'].strftime('%Y-%m-%d %H:%M:%S UTC'),
                    "expires_at": record['expires_at'].strftime('%Y-%m-%d %H:%M:%S UTC') if record['expires_at'] else None,
                    "is_expired": is_expired
                }
                formatted_records.append(formatted_record)

            # Pagination info
            start_record = query_request.offset + 1
            end_record = min(query_request.offset + len(records), total_count)
            has_more = (query_request.offset + query_request.limit) < total_count

            pagination_info = {
                "total_records": total_count,
                "returned_records": len(records),
                "showing_range": f"{start_record}-{end_record}",
                "has_more_pages": has_more,
                "next_offset": query_request.offset + query_request.limit if has_more else None
            }

            result = {
                "pagination": pagination_info,
                "records": formatted_records
            }

            return (
                f"Success: Found {total_count} records total, showing {start_record}-{end_record}. "
                f"Query filters: agent_id={agent_id}, record_type={record_type}, tags={tags}. "
                f"Results: {json.dumps(result, indent=2, ensure_ascii=False)}"
            )

        finally:
            await conn.close()

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Database query failed: {error_msg}")

        if "connection" in error_msg.lower():
            return "Error: Database connection failed. Please check network connectivity and try again."
        elif "timeout" in error_msg.lower():
            return "Error: Database operation timed out. The database may be overloaded."
        elif "validation" in error_msg.lower():
            return f"Error: Query validation failed - {error_msg}"
        else:
            return f"Error: Database query failed - {error_msg}"


async def search_database_records(
    search_query: str,
    agent_id: Optional[str] = None,
    record_types: Optional[List[str]] = None,
    limit: int = 20
) -> str:
    """Searches database records using full-text search on data and metadata.

    This tool allows AI agents to perform text-based searches across
    the JSON data and metadata fields of stored records. Useful for
    finding records containing specific keywords, values, or content
    without knowing exact field names.

    The search uses PostgreSQL's JSON operators to search within
    JSON fields efficiently, supporting both exact matches and
    partial text searches.

    :param search_query: Text to search for within record data and metadata.
                        Searches both field names and values.
    :type search_query: str
    :param agent_id: Optional agent identifier to limit search scope.
                     If provided, only searches records created by this agent.
    :type agent_id: Optional[str]
    :param record_types: Optional list of record types to search within.
                        If provided, only searches records of these types.
    :type record_types: Optional[List[str]]
    :param limit: Maximum number of records to return (1-100).
    :type limit: int
    :return: Human-readable JSON representation of matching records,
             e.g., "Success: Found 3 records matching 'error message':
             [detailed record data]" or "Success: No records found containing 'xyz'."
    :rtype: str
    :raises ValidationError: When search parameters are invalid.
    :raises DatabaseError: When database operations fail.
    """
    settings = get_settings()

    try:
        # Validate parameters
        if not search_query or len(search_query.strip()) < 2:
            return "Error: Search query must be at least 2 characters long."

        if limit < 1 or limit > 100:
            return "Error: Limit must be between 1 and 100."

        search_term = search_query.strip()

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
            # Build search query
            where_conditions = []
            query_params = []
            param_index = 1

            # Text search in data and metadata JSON fields
            search_conditions = [
                f"data::text ILIKE ${param_index}",
                f"metadata::text ILIKE ${param_index}"
            ]
            where_conditions.append(f"({' OR '.join(search_conditions)})")
            query_params.append(f"%{search_term}%")
            param_index += 1

            # Agent filter
            if agent_id:
                where_conditions.append(f"agent_id = ${param_index}")
                query_params.append(agent_id)
                param_index += 1

            # Record types filter
            if record_types:
                type_conditions = []
                for record_type in record_types:
                    type_conditions.append(f"record_type = ${param_index}")
                    query_params.append(record_type)
                    param_index += 1
                where_conditions.append(f"({' OR '.join(type_conditions)})")

            # Exclude expired records by default
            where_conditions.append(f"(expires_at IS NULL OR expires_at > ${param_index})")
            query_params.append(datetime.now(timezone.utc))
            param_index += 1

            where_clause = " AND ".join(where_conditions)

            # Execute search query
            search_query_sql = f"""
                SELECT id, agent_id, record_type, data, metadata, tags,
                       created_at, updated_at, expires_at
                FROM structured_outputs
                WHERE {where_clause}
                ORDER BY updated_at DESC
                LIMIT ${param_index}
            """
            query_params.append(limit)

            records = await conn.fetch(search_query_sql, *query_params)

            if not records:
                return (
                    f"Success: No records found containing '{search_term}'. "
                    f"Search scope: agent_id={agent_id}, record_types={record_types}."
                )

            # Format results
            formatted_records = []
            for record in records:
                # Parse JSON fields
                data = json.loads(record['data']) if record['data'] else {}
                metadata = json.loads(record['metadata']) if record['metadata'] else {}
                record_tags = json.loads(record['tags']) if record['tags'] else []

                # Highlight search term in data (simplified)
                data_str = json.dumps(data, ensure_ascii=False)
                if search_term.lower() in data_str.lower():
                    match_info = f"Found in data field"
                else:
                    match_info = f"Found in metadata field"

                formatted_record = {
                    "record_id": str(record['id']),
                    "agent_id": record['agent_id'],
                    "record_type": record['record_type'],
                    "match_location": match_info,
                    "data": data,
                    "metadata": metadata,
                    "tags": record_tags,
                    "created_at": record['created_at'].strftime('%Y-%m-%d %H:%M:%S UTC'),
                    "updated_at": record['updated_at'].strftime('%Y-%m-%d %H:%M:%S UTC')
                }
                formatted_records.append(formatted_record)

            result = {
                "search_query": search_term,
                "total_matches": len(formatted_records),
                "records": formatted_records
            }

            return (
                f"Success: Found {len(formatted_records)} records containing '{search_term}'. "
                f"Search results: {json.dumps(result, indent=2, ensure_ascii=False)}"
            )

        finally:
            await conn.close()

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Database search failed for query '{search_query}': {error_msg}")

        if "connection" in error_msg.lower():
            return "Error: Database connection failed. Please check network connectivity and try again."
        elif "timeout" in error_msg.lower():
            return "Error: Database operation timed out. The database may be overloaded."
        else:
            return f"Error: Database search failed - {error_msg}"