"""
Database Store Operations for MYCELIS Platform.

Provides secure database record storage functionality for AI agents
including data validation, sanitization, and comprehensive error handling.
"""

import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.logging import get_logger, PerformanceTimer
from ..database_schema_tools import (
    DatabaseRecord,
    DatabaseOperationResult,
    DatabaseValidationUtils
)
from .base import DatabaseWriteToolsBase

logger = get_logger(__name__)


class DatabaseStoreOperations(DatabaseWriteToolsBase):
    """
    Database store operations for secure data storage.

    Provides functionality for storing structured data records with
    validation, security checks, and comprehensive audit logging.
    Inherits base functionality from DatabaseWriteToolsBase.

    Key Features:
    - Secure record storage with data validation
    - Comprehensive sanitization and security checks
    - Transaction management with automatic rollback
    - Performance monitoring and audit logging
    - Support for metadata, tags, and expiration
    """

    async def store_record(
        self,
        agent_id: str,
        record_type: str,
        data: Dict[str, Any],
        session: AsyncSession,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        expires_at: Optional[datetime] = None
    ) -> str:
        """
        Store a structured data record for agent collaboration and state management.

        Creates a new database record with the provided data, metadata, and
        classification information. Includes validation, security checks,
        and comprehensive error handling.

        :param agent_id: Unique identifier of the agent storing the record
        :type agent_id: str
        :param record_type: Type classification for the record (e.g., "task_result", "shared_state")
        :type record_type: str
        :param data: Structured data payload to store
        :type data: Dict[str, Any]
        :param session: Active database session for the operation
        :type session: AsyncSession
        :param metadata: Optional additional metadata for the record
        :type metadata: Optional[Dict[str, Any]]
        :param tags: Optional tags for categorization and filtering
        :type tags: Optional[List[str]]
        :param expires_at: Optional expiration timestamp for automatic cleanup
        :type expires_at: Optional[datetime]
        :return: JSON string with operation result and record ID
        :rtype: str
        :raises ValueError: For invalid parameters or data validation failures
        :raises RuntimeError: For database operation failures
        """
        start_time = self._get_operation_start_time()

        try:
            async with PerformanceTimer("store_database_record", async_mode=True):
                logger.info(
                    "store_database_record_started",
                    agent_id=agent_id,
                    record_type=record_type,
                    data_keys=list(data.keys()) if data else []
                )

                # Sanitize and validate data
                sanitized_data = DatabaseValidationUtils.sanitize_record_data(data)
                if not DatabaseValidationUtils.validate_record_size(sanitized_data):
                    raise ValueError("Record data exceeds maximum size limit (10MB)")

                # Create and validate record
                record_id = str(uuid.uuid4())
                record = DatabaseRecord(
                    id=record_id,
                    agent_id=agent_id,
                    record_type=record_type,
                    data=sanitized_data,
                    metadata=metadata or {},
                    tags=tags or [],
                    created_at=start_time,
                    updated_at=start_time,
                    expires_at=expires_at
                )

                # Store in structured_outputs table
                insert_query = text("""
                    INSERT INTO structured_outputs
                    (id, agent_id, record_type, data, metadata, tags, created_at, updated_at, expires_at)
                    VALUES
                    (:id, :agent_id, :record_type, :data, :metadata, :tags, :created_at, :updated_at, :expires_at)
                """)

                await session.execute(insert_query, {
                    "id": record.id,
                    "agent_id": record.agent_id,
                    "record_type": record.record_type,
                    "data": json.dumps(record.data),
                    "metadata": json.dumps(record.metadata),
                    "tags": json.dumps(record.tags),
                    "created_at": record.created_at,
                    "updated_at": record.updated_at,
                    "expires_at": record.expires_at
                })

                await session.commit()

                end_time = datetime.now(timezone.utc)
                execution_time = (end_time - start_time).total_seconds() * 1000

                result = DatabaseOperationResult(
                    success=True,
                    operation="store_record",
                    record_id=record_id,
                    records_affected=1,
                    execution_time_ms=execution_time,
                    message=f"Successfully stored record {record_id}",
                    metadata={
                        "agent_id": agent_id,
                        "record_type": record_type,
                        "data_size": len(json.dumps(record.data)),
                        "tags_count": len(record.tags)
                    }
                )

                self._add_to_history(result)

                logger.info(
                    "store_database_record_completed",
                    record_id=record_id,
                    agent_id=agent_id,
                    execution_time_ms=execution_time
                )

                return json.dumps(result.dict(), indent=2, default=str)

        except ValueError as e:
            await session.rollback()
            error_msg = str(e)
            logger.error(
                "store_database_record_validation_failed",
                agent_id=agent_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "store_record",
                "error": error_msg,
                "error_code": "VALIDATION_FAILED"
            }, indent=2)

        except SQLAlchemyError as e:
            await session.rollback()
            error_msg = f"Database operation failed: {str(e)}"
            logger.error(
                "store_database_record_db_failed",
                agent_id=agent_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "store_record",
                "error": "Database operation failed",
                "error_code": "DATABASE_ERROR"
            }, indent=2)

        except Exception as e:
            await session.rollback()
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(
                "store_database_record_failed",
                agent_id=agent_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "store_record",
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR"
            }, indent=2)