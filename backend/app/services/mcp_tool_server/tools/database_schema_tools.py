"""
Database Schema Tools - Data Models and Validation for Database Operations.

This module provides data models, validation utilities, and schema definitions
for database operations in the MCP Tool Server. It ensures type safety,
data validation, and consistent structure across all database interactions.
"""

import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass

from pydantic import BaseModel, Field, validator

from app.core.logging import get_logger

logger = get_logger(__name__)


class DatabaseRecord(BaseModel):
    """Database record model for structured data storage and retrieval.

    Represents a structured data record with metadata for agent collaboration
    and state management. Includes validation, typing, and audit information.
    """

    id: Optional[str] = Field(None, description="Unique record identifier")
    agent_id: str = Field(..., description="Agent that created this record")
    record_type: str = Field(..., description="Type classification for the record")
    data: Dict[str, Any] = Field(..., description="Main data payload")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    tags: List[str] = Field(default_factory=list, description="Classification tags")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: Optional[datetime] = Field(None, description="Optional expiration timestamp")

    @validator('record_type')
    def validate_record_type(cls, v):
        """Validates record type format and allowed values.

        :param v: Record type string to validate
        :type v: str
        :return: Validated record type
        :rtype: str
        :raises ValueError: If record type is invalid
        """
        if not v or len(v.strip()) == 0:
            raise ValueError("Record type cannot be empty")
        if len(v) > 100:
            raise ValueError("Record type cannot exceed 100 characters")
        return v.strip()

    @validator('agent_id')
    def validate_agent_id(cls, v):
        """Validates agent ID format.

        :param v: Agent ID string to validate
        :type v: str
        :return: Validated agent ID
        :rtype: str
        :raises ValueError: If agent ID is invalid
        """
        if not v or len(v.strip()) == 0:
            raise ValueError("Agent ID cannot be empty")
        return v.strip()

    @validator('data')
    def validate_data_structure(cls, v):
        """Validates data structure and serialization compatibility.

        :param v: Data dictionary to validate
        :type v: Dict[str, Any]
        :return: Validated data dictionary
        :rtype: Dict[str, Any]
        :raises ValueError: If data structure is invalid
        """
        if not isinstance(v, dict):
            raise ValueError("Data must be a dictionary")

        # Test JSON serialization
        try:
            json.dumps(v)
        except (TypeError, ValueError) as e:
            raise ValueError(f"Data must be JSON serializable: {str(e)}")

        return v


class QueryParameters(BaseModel):
    """Parameters for database query operations with filtering and pagination.

    Provides structured parameters for querying database records with support
    for filtering, sorting, pagination, and advanced search capabilities.
    """

    agent_id: Optional[str] = Field(None, description="Filter by specific agent")
    record_type: Optional[str] = Field(None, description="Filter by record type")
    tags: Optional[List[str]] = Field(None, description="Filter by tags (any match)")
    tags_all: Optional[List[str]] = Field(None, description="Filter by tags (all must match)")
    created_after: Optional[datetime] = Field(None, description="Filter by creation date (after)")
    created_before: Optional[datetime] = Field(None, description="Filter by creation date (before)")
    updated_after: Optional[datetime] = Field(None, description="Filter by update date (after)")
    updated_before: Optional[datetime] = Field(None, description="Filter by update date (before)")
    search_text: Optional[str] = Field(None, description="Full-text search in data/metadata")
    limit: int = Field(100, ge=1, le=1000, description="Maximum number of records to return")
    offset: int = Field(0, ge=0, description="Number of records to skip for pagination")
    sort_by: str = Field("created_at", description="Field to sort by")
    sort_order: str = Field("desc", regex="^(asc|desc)$", description="Sort order")
    include_expired: bool = Field(False, description="Include expired records")

    @validator('search_text')
    def validate_search_text(cls, v):
        """Validates search text for security and length.

        :param v: Search text to validate
        :type v: Optional[str]
        :return: Validated search text
        :rtype: Optional[str]
        :raises ValueError: If search text is invalid
        """
        if v is not None:
            if len(v) > 1000:
                raise ValueError("Search text cannot exceed 1000 characters")
            # Basic SQL injection prevention
            if any(keyword in v.lower() for keyword in ['drop', 'delete', 'insert', 'update', 'exec']):
                raise ValueError("Search text contains prohibited keywords")
        return v

    @validator('sort_by')
    def validate_sort_field(cls, v):
        """Validates sort field name.

        :param v: Sort field name to validate
        :type v: str
        :return: Validated sort field name
        :rtype: str
        :raises ValueError: If sort field is invalid
        """
        allowed_fields = [
            'created_at', 'updated_at', 'record_type', 'agent_id', 'expires_at'
        ]
        if v not in allowed_fields:
            raise ValueError(f"Sort field must be one of: {', '.join(allowed_fields)}")
        return v


class DatabaseOperationResult(BaseModel):
    """Result model for database operations with detailed status and metrics.

    Provides structured result information for database operations including
    success status, performance metrics, error details, and operation metadata.
    """

    success: bool = Field(..., description="Operation success status")
    operation: str = Field(..., description="Type of operation performed")
    record_id: Optional[str] = Field(None, description="ID of affected record")
    records_affected: int = Field(0, description="Number of records affected")
    execution_time_ms: float = Field(..., description="Operation execution time in milliseconds")
    message: str = Field(..., description="Human-readable result message")
    error_code: Optional[str] = Field(None, description="Error code if operation failed")
    error_details: Optional[str] = Field(None, description="Detailed error information")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional operation metadata")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class DatabaseSecurityContext:
    """Security context for database operations with permission and audit information.

    Contains security-related information for database operations including
    agent permissions, operation context, and audit trail data.
    """

    agent_id: str
    operation_type: str
    resource_type: str
    requested_permissions: List[str]
    granted_permissions: List[str]
    audit_context: Dict[str, Any]

    def has_permission(self, permission: str) -> bool:
        """Check if the security context has a specific permission.

        :param permission: Permission to check
        :type permission: str
        :return: True if permission is granted, False otherwise
        :rtype: bool
        """
        return permission in self.granted_permissions

    def validate_operation(self, operation: str) -> bool:
        """Validate if the current operation is allowed in this security context.

        :param operation: Operation to validate
        :type operation: str
        :return: True if operation is allowed, False otherwise
        :rtype: bool
        """
        operation_permissions = {
            'store': ['database.write', 'database.create'],
            'retrieve': ['database.read'],
            'update': ['database.write', 'database.update'],
            'delete': ['database.write', 'database.delete'],
            'query': ['database.read', 'database.query']
        }

        required_perms = operation_permissions.get(operation, [])
        return any(self.has_permission(perm) for perm in required_perms)


class DatabaseValidationUtils:
    """Utility class for database validation and sanitization operations.

    Provides common validation and sanitization methods for database
    operations to ensure data integrity and security.
    """

    @staticmethod
    def sanitize_record_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize record data for safe database storage.

        :param data: Raw data dictionary to sanitize
        :type data: Dict[str, Any]
        :return: Sanitized data dictionary
        :rtype: Dict[str, Any]
        """
        # Remove null bytes and control characters
        sanitized = {}
        for key, value in data.items():
            if isinstance(value, str):
                # Remove null bytes and control characters
                sanitized[key] = value.replace('\x00', '').replace('\r', '').replace('\n', ' ')
            elif isinstance(value, dict):
                sanitized[key] = DatabaseValidationUtils.sanitize_record_data(value)
            elif isinstance(value, list):
                sanitized[key] = [
                    DatabaseValidationUtils.sanitize_record_data(item) if isinstance(item, dict)
                    else str(item).replace('\x00', '') if isinstance(item, str)
                    else item
                    for item in value
                ]
            else:
                sanitized[key] = value

        return sanitized

    @staticmethod
    def validate_record_size(data: Dict[str, Any]) -> bool:
        """Validate that record data size is within acceptable limits.

        :param data: Data dictionary to validate
        :type data: Dict[str, Any]
        :return: True if size is acceptable, False otherwise
        :rtype: bool
        """
        try:
            serialized = json.dumps(data)
            size_mb = len(serialized.encode('utf-8')) / (1024 * 1024)
            return size_mb <= 10.0  # 10MB limit
        except (TypeError, ValueError):
            return False

    @staticmethod
    def generate_operation_id() -> str:
        """Generate a unique operation ID for tracking and auditing.

        :return: Unique operation identifier
        :rtype: str
        """
        import uuid
        return str(uuid.uuid4())

    @staticmethod
    def create_audit_context(
        agent_id: str,
        operation: str,
        resource_id: Optional[str] = None,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create audit context for database operations.

        :param agent_id: ID of the agent performing the operation
        :type agent_id: str
        :param operation: Type of operation being performed
        :type operation: str
        :param resource_id: ID of the resource being affected (optional)
        :type resource_id: Optional[str]
        :param additional_context: Additional context information (optional)
        :type additional_context: Optional[Dict[str, Any]]
        :return: Structured audit context
        :rtype: Dict[str, Any]
        """
        context = {
            "operation_id": DatabaseValidationUtils.generate_operation_id(),
            "agent_id": agent_id,
            "operation": operation,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "resource_id": resource_id
        }

        if additional_context:
            context.update(additional_context)

        return context


# Export key classes and utilities
__all__ = [
    'DatabaseRecord',
    'QueryParameters',
    'DatabaseOperationResult',
    'DatabaseSecurityContext',
    'DatabaseValidationUtils'
]