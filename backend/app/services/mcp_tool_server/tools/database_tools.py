"""
Database Tools - Secure database operations for inter-agent collaboration.

This module provides secure database access tools for AI agents to store and
retrieve structured data for collaboration, state management, and persistent
information sharing. The tools ensure data integrity, security validation,
and proper transaction management within the MYCELIS platform.

This is the main entry point that consolidates functionality from specialized
database tool modules:
- database_schema_tools: Data models and validation utilities
- database_write_tools: Storage, update, and deletion operations
- database_query_tools: Retrieval, filtering, and search operations

Key Features:
- Secure database operations with permission validation
- Structured data storage and retrieval for agent collaboration
- Transaction management and data integrity controls
- Schema validation and type safety
- Comprehensive audit logging and error handling
- Integration with existing MYCELIS database models

Security Considerations:
- All database operations are validated for permissions and safety
- SQL injection protection through parameterized queries
- Data sanitization and validation before storage
- Audit trails for all data modifications
- Rate limiting and quota management for fair usage
"""

# Import schema definitions and utilities
from .database_schema_tools import (
    DatabaseRecord,
    QueryParameters,
    DatabaseOperationResult,
    DatabaseSecurityContext,
    DatabaseValidationUtils
)

# Import write operations
from .database_write_tools import (
    DatabaseWriteTools,
    store_database_record,
    update_database_record,
    delete_database_record
)

# Import query operations
from .database_query_tools import (
    DatabaseQueryTools,
    retrieve_database_records,
    get_database_record_by_id
)

from app.core.logging import get_logger

logger = get_logger(__name__)


class DatabaseTools:
    """Consolidated database tools providing secure data operations for agent collaboration.

    This class provides a unified interface to all database operations by
    coordinating the specialized database tool modules. It maintains backward
    compatibility while leveraging the modular architecture for better
    maintainability and separation of concerns.

    Key Capabilities:
    - Unified interface to all database operations
    - Backward compatibility with existing code
    - Modular architecture for maintainability
    - Comprehensive operation history tracking
    - Performance monitoring across all operations

    The tools are designed to enable safe agent collaboration while maintaining
    data integrity and security throughout the platform.
    """

    def __init__(self):
        """Initialize consolidated database tools with component coordination."""
        self.write_tools = DatabaseWriteTools()
        self.query_tools = DatabaseQueryTools()

    async def store_record(self, *args, **kwargs):
        """Store a structured data record - delegates to write tools."""
        return await self.write_tools.store_record(*args, **kwargs)

    async def update_record(self, *args, **kwargs):
        """Update an existing database record - delegates to write tools."""
        return await self.write_tools.update_record(*args, **kwargs)

    async def delete_record(self, *args, **kwargs):
        """Delete a database record - delegates to write tools."""
        return await self.write_tools.delete_record(*args, **kwargs)

    async def retrieve_records(self, *args, **kwargs):
        """Retrieve database records with filtering - delegates to query tools."""
        return await self.query_tools.retrieve_records(*args, **kwargs)

    async def get_record_by_id(self, *args, **kwargs):
        """Get a specific record by ID - delegates to query tools."""
        return await self.query_tools.get_record_by_id(*args, **kwargs)

    def get_operation_history(self):
        """Get combined operation history from all tool modules."""
        write_history = self.write_tools.get_operation_history()
        query_history = self.query_tools.get_operation_history()

        # Combine and sort by timestamp
        combined_history = write_history + query_history
        combined_history.sort(key=lambda x: x.timestamp, reverse=True)

        return combined_history

    def get_service_status(self):
        """Get comprehensive status of all database tool services."""
        return {
            "write_tools_operational": True,
            "query_tools_operational": True,
            "combined_history_count": len(self.get_operation_history()),
            "write_operations_count": len(self.write_tools.get_operation_history()),
            "query_operations_count": len(self.query_tools.get_operation_history())
        }


# Export all functionality for backward compatibility and external use
__all__ = [
    # Schema and validation classes
    'DatabaseRecord',
    'QueryParameters',
    'DatabaseOperationResult',
    'DatabaseSecurityContext',
    'DatabaseValidationUtils',

    # Tool classes
    'DatabaseTools',
    'DatabaseWriteTools',
    'DatabaseQueryTools',

    # Public API functions
    'store_database_record',
    'update_database_record',
    'delete_database_record',
    'retrieve_database_records',
    'get_database_record_by_id'
]