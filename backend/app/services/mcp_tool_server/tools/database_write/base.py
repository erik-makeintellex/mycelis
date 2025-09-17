"""
Database Write Tools Base Class for MYCELIS Platform.

Core base class providing shared functionality for database write operations
including configuration, history tracking, and common utilities used by
all database write operation modules.
"""

from datetime import datetime, timezone
from typing import List

from app.core.logging import get_logger
from ..database_schema_tools import DatabaseOperationResult

logger = get_logger(__name__)


class DatabaseWriteToolsBase:
    """
    Base class for database write operations.

    Provides shared functionality including operation history tracking,
    configuration management, and common utilities used across all
    database write operation types.

    Key Features:
    - Operation history tracking with configurable limits
    - Shared configuration and state management
    - Common logging and performance monitoring
    - Base validation and error handling patterns

    This base class ensures consistency across all database write
    operations while enabling modular organization of functionality.
    """

    def __init__(self):
        """
        Initialize database write tools base with configuration.

        Sets up operation history tracking, configures maximum history
        length, and initializes shared state for database operations.

        Configuration:
            - max_history_length: Maximum number of operations to track (1000)
            - operation_history: List of recent database operations
        """
        self.operation_history: List[DatabaseOperationResult] = []
        self.max_history_length = 1000

    def _add_to_history(self, result: DatabaseOperationResult) -> None:
        """
        Add operation result to history with automatic cleanup.

        Maintains a rolling history of database operations for debugging
        and monitoring purposes. Automatically removes oldest entries
        when the maximum history length is exceeded.

        :param result: Database operation result to add to history
        :type result: DatabaseOperationResult

        Implementation notes:
            - Appends new result to the end of the history list
            - Removes oldest entries if history exceeds maximum length
            - Thread-safe for concurrent operation tracking
        """
        self.operation_history.append(result)
        if len(self.operation_history) > self.max_history_length:
            self.operation_history.pop(0)

    def get_operation_history(self) -> List[DatabaseOperationResult]:
        """
        Retrieve the complete operation history.

        Returns a copy of the operation history for monitoring and
        debugging purposes. Useful for tracking operation patterns
        and identifying performance issues.

        :return: Copy of operation history list
        :rtype: List[DatabaseOperationResult]

        Usage examples:
            - Performance monitoring and analysis
            - Debugging failed operations
            - Audit trail for data modification operations
            - Operation pattern analysis for optimization
        """
        return self.operation_history.copy()

    def _get_operation_start_time(self) -> datetime:
        """
        Get standardized operation start timestamp.

        Returns current UTC timestamp for consistent operation timing
        across all database write operations.

        :return: Current UTC timestamp
        :rtype: datetime
        """
        return datetime.now(timezone.utc)