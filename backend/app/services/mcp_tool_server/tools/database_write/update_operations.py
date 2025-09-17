"""
Database Update Operations for MYCELIS Platform.

Provides secure database record update functionality for AI agents
including field-level updates, validation, and comprehensive error handling.
"""

import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.logging import get_logger, PerformanceTimer
from ..database_schema_tools import (
    DatabaseOperationResult,
    DatabaseValidationUtils
)
from .base import DatabaseWriteToolsBase

logger = get_logger(__name__)


class DatabaseUpdateOperations(DatabaseWriteToolsBase):
    """
    Database update operations for secure data modification.

    Provides functionality for updating existing database records with
    field-level granularity, validation, and comprehensive audit logging.
    Inherits base functionality from DatabaseWriteToolsBase.

    Key Features:
    - Field-level record updates with selective modification
    - Comprehensive validation and security checks
    - Transaction management with automatic rollback
    - Performance monitoring and audit logging
    - Record existence verification before updates
    """

    async def update_record(
        self,
        record_id: str,
        session: AsyncSession,
        data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        expires_at: Optional[datetime] = None
    ) -> str:
        """
        Update an existing database record with new data or metadata.

        Modifies specific fields of an existing record while preserving others.
        Includes validation, security checks, and comprehensive audit logging
        for all modifications.

        :param record_id: Unique identifier of the record to update
        :type record_id: str
        :param session: Active database session for the operation
        :type session: AsyncSession
        :param data: Optional new data payload (completely replaces existing data)
        :type data: Optional[Dict[str, Any]]
        :param metadata: Optional new metadata (completely replaces existing metadata)
        :type metadata: Optional[Dict[str, Any]]
        :param tags: Optional new tags (completely replaces existing tags)
        :type tags: Optional[List[str]]
        :param expires_at: Optional new expiration timestamp
        :type expires_at: Optional[datetime]
        :return: JSON string with operation result
        :rtype: str
        :raises ValueError: For invalid parameters or record not found
        :raises RuntimeError: For database operation failures
        """
        start_time = self._get_operation_start_time()

        try:
            async with PerformanceTimer("update_database_record", async_mode=True):
                logger.info("update_database_record_started", record_id=record_id)

                # Check if record exists
                check_query = text("SELECT id FROM structured_outputs WHERE id = :record_id")
                check_result = await session.execute(check_query, {"record_id": record_id})

                if not check_result.fetchone():
                    return json.dumps({
                        "success": False,
                        "operation": "update_record",
                        "error": f"Record with ID {record_id} not found",
                        "error_code": "RECORD_NOT_FOUND"
                    }, indent=2)

                # Build update query based on provided parameters
                update_fields = ["updated_at = :updated_at"]
                update_params = {
                    "record_id": record_id,
                    "updated_at": start_time
                }

                if data is not None:
                    # Sanitize and validate data
                    sanitized_data = DatabaseValidationUtils.sanitize_record_data(data)
                    if not DatabaseValidationUtils.validate_record_size(sanitized_data):
                        raise ValueError("Record data exceeds maximum size limit (10MB)")
                    update_fields.append("data = :data")
                    update_params["data"] = json.dumps(sanitized_data)

                if metadata is not None:
                    update_fields.append("metadata = :metadata")
                    update_params["metadata"] = json.dumps(metadata)

                if tags is not None:
                    update_fields.append("tags = :tags")
                    update_params["tags"] = json.dumps(tags)

                if expires_at is not None:
                    update_fields.append("expires_at = :expires_at")
                    update_params["expires_at"] = expires_at

                update_query = text(f"""
                    UPDATE structured_outputs
                    SET {', '.join(update_fields)}
                    WHERE id = :record_id
                """)

                result = await session.execute(update_query, update_params)
                await session.commit()

                end_time = datetime.now(timezone.utc)
                execution_time = (end_time - start_time).total_seconds() * 1000

                operation_result = DatabaseOperationResult(
                    success=True,
                    operation="update_record",
                    record_id=record_id,
                    records_affected=result.rowcount,
                    execution_time_ms=execution_time,
                    message=f"Successfully updated record {record_id}",
                    metadata={
                        "fields_updated": len(update_fields) - 1,  # Exclude updated_at
                        "updated_data": data is not None,
                        "updated_metadata": metadata is not None,
                        "updated_tags": tags is not None,
                        "updated_expires_at": expires_at is not None
                    }
                )

                self._add_to_history(operation_result)

                logger.info(
                    "update_database_record_completed",
                    record_id=record_id,
                    execution_time_ms=execution_time
                )

                return json.dumps(operation_result.dict(), indent=2, default=str)

        except ValueError as e:
            await session.rollback()
            error_msg = str(e)
            logger.error(
                "update_database_record_validation_failed",
                record_id=record_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "update_record",
                "error": error_msg,
                "error_code": "VALIDATION_FAILED"
            }, indent=2)

        except SQLAlchemyError as e:
            await session.rollback()
            error_msg = f"Database operation failed: {str(e)}"
            logger.error(
                "update_database_record_db_failed",
                record_id=record_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "update_record",
                "error": "Database operation failed",
                "error_code": "DATABASE_ERROR"
            }, indent=2)

        except Exception as e:
            await session.rollback()
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(
                "update_database_record_failed",
                record_id=record_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "update_record",
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR"
            }, indent=2)