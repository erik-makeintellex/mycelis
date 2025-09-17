"""
Database Query Tools - Data Retrieval and Search Operations.

This module provides a unified import point for the database query system.
The actual implementation is modularized across multiple files for better
maintainability and adherence to the 250-line limit requirement.

Module structure:
- main.py: Main DatabaseQueryTools class with query operations
- wrappers.py: MCP Tool Server interface wrapper functions
"""

# Re-export all database query functionality from the modular implementation
from .database_query.main import DatabaseQueryTools
from .database_query.wrappers import (
    retrieve_database_records,
    get_database_record_by_id
)

# Maintain backward compatibility with existing imports
__all__ = [
    "DatabaseQueryTools",
    "retrieve_database_records",
    "get_database_record_by_id",
]