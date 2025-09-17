"""
Database Delete Operations for MYCELIS Platform.

Provides secure database record deletion functionality for AI agents
including existence verification, audit logging, and comprehensive error handling.
"""

import json
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.logging import get_logger, PerformanceTimer
from ..database_schema_tools import DatabaseOperationResult
from .base import DatabaseWriteToolsBase

logger = get_logger(__name__)


class DatabaseDeleteOperations(DatabaseWriteToolsBase):
    """
    Database delete operations for secure data removal.

    Provides functionality for safely deleting database records with
    existence verification, audit logging, and comprehensive error handling.
    Inherits base functionality from DatabaseWriteToolsBase.

    Key Features:
    - Secure record deletion with existence verification
    - Comprehensive audit logging for deletion operations
    - Transaction management with automatic rollback
    - Performance monitoring and error tracking
    - Permanent deletion with appropriate warnings
    """

    async def delete_record(
        self,
        record_id: str,
        session: AsyncSession
    ) -> str:
        """
        Delete a database record by its unique identifier.

        Permanently removes a record from the database with proper validation
        and audit logging. This action cannot be undone.

        :param record_id: Unique identifier of the record to delete
        :type record_id: str
        :param session: Active database session for the operation
        :type session: AsyncSession
        :return: JSON string with operation result
        :rtype: str
        :raises ValueError: For invalid record ID
        :raises RuntimeError: For database operation failures
        """
        start_time = self._get_operation_start_time()

        try:
            async with PerformanceTimer("delete_database_record", async_mode=True):
                logger.info("delete_database_record_started", record_id=record_id)

                # Check if record exists before deletion
                check_query = text("SELECT id FROM structured_outputs WHERE id = :record_id")
                check_result = await session.execute(check_query, {"record_id": record_id})

                if not check_result.fetchone():
                    return json.dumps({
                        "success": False,
                        "operation": "delete_record",
                        "error": f"Record with ID {record_id} not found",
                        "error_code": "RECORD_NOT_FOUND"
                    }, indent=2)

                # Delete the record
                delete_query = text("DELETE FROM structured_outputs WHERE id = :record_id")
                result = await session.execute(delete_query, {"record_id": record_id})
                await session.commit()

                end_time = datetime.now(timezone.utc)
                execution_time = (end_time - start_time).total_seconds() * 1000

                operation_result = DatabaseOperationResult(
                    success=True,
                    operation="delete_record",
                    record_id=record_id,
                    records_affected=result.rowcount,
                    execution_time_ms=execution_time,
                    message=f"Successfully deleted record {record_id}",
                    metadata={
                        "permanent_deletion": True
                    }
                )

                self._add_to_history(operation_result)

                logger.info(
                    "delete_database_record_completed",
                    record_id=record_id,
                    execution_time_ms=execution_time
                )

                return json.dumps(operation_result.dict(), indent=2, default=str)

        except SQLAlchemyError as e:
            await session.rollback()
            error_msg = f"Database operation failed: {str(e)}"
            logger.error(
                "delete_database_record_db_failed",
                record_id=record_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "delete_record",
                "error": "Database operation failed",
                "error_code": "DATABASE_ERROR"
            }, indent=2)

        except Exception as e:
            await session.rollback()
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(
                "delete_database_record_failed",
                record_id=record_id,
                error=error_msg
            )
            return json.dumps({
                "success": False,
                "operation": "delete_record",
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR"
            }, indent=2)