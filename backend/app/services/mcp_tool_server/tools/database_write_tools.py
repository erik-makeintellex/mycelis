"""
Database Write Tools - Data Storage, Update, and Delete Operations.

This module provides a unified import point for the database write system.
The actual implementation is modularized across multiple files for better
maintainability and adherence to the 250-line limit requirement.

Module structure:
- base.py: Base class with shared functionality and history tracking
- store_operations.py: Database record storage operations
- update_operations.py: Database record update operations
- delete_operations.py: Database record deletion operations
- main.py: Main DatabaseWriteTools class combining all operations
- wrappers.py: MCP Tool Server interface wrapper functions
"""

# Re-export all database write functionality from the modular implementation
from .database_write.main import DatabaseWriteTools
from .database_write.wrappers import (
    store_database_record,
    update_database_record,
    delete_database_record
)
from .database_write.base import DatabaseWriteToolsBase
from .database_write.store_operations import DatabaseStoreOperations
from .database_write.update_operations import DatabaseUpdateOperations
from .database_write.delete_operations import DatabaseDeleteOperations

# Maintain backward compatibility with existing imports
__all__ = [
    "DatabaseWriteTools",
    "store_database_record",
    "update_database_record",
    "delete_database_record",
    "DatabaseWriteToolsBase",
    "DatabaseStoreOperations",
    "DatabaseUpdateOperations",
    "DatabaseDeleteOperations",
]