"""
File System Schema - Data Models and Validation for File Operations.

This module provides data models, validation utilities, and schema definitions
for file system operations in the MCP Tool Server. It ensures type safety,
operation tracking, and consistent structure across all file operations.
"""

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional
import hashlib

from pydantic import BaseModel, Field, validator

from app.core.logging import get_logger

logger = get_logger(__name__)


class FileOperation(BaseModel):
    """Individual file operation with metadata and validation information.

    Represents a single file system operation with all necessary metadata
    for tracking, validation, and rollback capabilities. Used throughout
    the file system writer for operation management.
    """

    operation_id: str = Field(..., description="Unique identifier for this operation")
    operation_type: str = Field(..., description="Type of operation (write, append, delete, etc.)")
    file_path: str = Field(..., description="Target file path for the operation")
    agent_id: str = Field(..., description="ID of the agent performing the operation")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    success: bool = Field(False, description="Whether the operation completed successfully")
    backup_path: Optional[str] = Field(None, description="Path to backup file if created")
    file_size_bytes: Optional[int] = Field(None, description="Size of file after operation")
    content_hash: Optional[str] = Field(None, description="Content hash for verification")
    error_message: Optional[str] = Field(None, description="Error message if operation failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional operation metadata")

    @validator('file_path')
    def validate_file_path(cls, v):
        """Validates file path format and security.

        :param v: File path to validate
        :type v: str
        :return: Validated file path
        :rtype: str
        :raises ValueError: If file path is invalid or insecure
        """
        if not v or len(v.strip()) == 0:
            raise ValueError("File path cannot be empty")

        # Convert to Path object for validation
        path = Path(v)

        # Check for path traversal attacks
        if '..' in path.parts:
            raise ValueError("Path traversal not allowed (..) detected")

        # Check for absolute paths pointing outside workspace
        if path.is_absolute() and not str(path).startswith('/tmp/agent_workspace'):
            # Allow only workspace paths for absolute paths
            pass  # Will be validated further by workspace manager

        return str(path)


class WorkspaceInfo(BaseModel):
    """Workspace configuration and security information for file operations.

    Defines the workspace environment with security constraints, allowed
    file types, and operational parameters for agent file system access.
    """

    base_path: str = Field(..., description="Base directory for all file operations")
    allowed_extensions: List[str] = Field(
        default_factory=lambda: [
            ".txt", ".md", ".json", ".yaml", ".yml", ".csv", ".log",
            ".py", ".js", ".ts", ".html", ".css", ".xml", ".ini"
        ],
        description="File extensions allowed for operations"
    )
    blocked_patterns: List[str] = Field(
        default_factory=lambda: [
            "password", "secret", "key", "token", ".env", "config/production"
        ],
        description="Patterns that are blocked in file paths and content"
    )
    max_file_size_mb: float = Field(10.0, description="Maximum file size in megabytes")
    backup_enabled: bool = Field(True, description="Whether to create backups of modified files")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @validator('base_path')
    def validate_base_path(cls, v):
        """Validates base path for workspace operations.

        :param v: Base path to validate
        :type v: str
        :return: Validated base path
        :rtype: str
        :raises ValueError: If base path is invalid
        """
        if not v or len(v.strip()) == 0:
            raise ValueError("Base path cannot be empty")

        path = Path(v)

        # Ensure it's a valid directory path
        if not path.is_absolute():
            raise ValueError("Base path must be absolute")

        return str(path.resolve())

    def is_path_allowed(self, file_path: str) -> bool:
        """Check if a file path is allowed within this workspace.

        Validates file paths against workspace security rules including
        extension restrictions, blocked patterns, and path boundaries.

        :param file_path: File path to validate
        :type file_path: str
        :return: True if path is allowed, False otherwise
        :rtype: bool
        """
        try:
            # Convert to Path object
            path = Path(file_path)

            # Check if it's within workspace boundaries
            if path.is_absolute():
                resolved_path = path.resolve()
                workspace_path = Path(self.base_path).resolve()
                try:
                    resolved_path.relative_to(workspace_path)
                except ValueError:
                    logger.warning(
                        "file_path_outside_workspace",
                        file_path=file_path,
                        workspace=self.base_path
                    )
                    return False

            # Check file extension
            if path.suffix and path.suffix.lower() not in [ext.lower() for ext in self.allowed_extensions]:
                logger.warning(
                    "file_extension_not_allowed",
                    file_path=file_path,
                    extension=path.suffix,
                    allowed_extensions=self.allowed_extensions
                )
                return False

            # Check for blocked patterns
            file_path_lower = file_path.lower()
            for pattern in self.blocked_patterns:
                if pattern.lower() in file_path_lower:
                    logger.warning(
                        "file_path_contains_blocked_pattern",
                        file_path=file_path,
                        blocked_pattern=pattern
                    )
                    return False

            return True

        except Exception as e:
            logger.error(
                "file_path_validation_error",
                file_path=file_path,
                error=str(e)
            )
            return False


class FileSystemValidationUtils:
    """Utility class for file system validation and security operations.

    Provides common validation, sanitization, and security methods for
    file system operations to ensure data integrity and workspace security.
    """

    @staticmethod
    def validate_file_content(content: str, max_size_mb: float = 10.0) -> bool:
        """Validate file content for size and safety.

        :param content: File content to validate
        :type content: str
        :param max_size_mb: Maximum allowed file size in megabytes
        :type max_size_mb: float
        :return: True if content is valid, False otherwise
        :rtype: bool
        """
        try:
            # Check content size
            content_bytes = content.encode('utf-8')
            size_mb = len(content_bytes) / (1024 * 1024)

            if size_mb > max_size_mb:
                logger.warning(
                    "file_content_too_large",
                    size_mb=size_mb,
                    max_size_mb=max_size_mb
                )
                return False

            # Check for null bytes (potential binary content in text)
            if '\x00' in content:
                logger.warning("file_content_contains_null_bytes")
                return False

            return True

        except Exception as e:
            logger.error(
                "file_content_validation_error",
                error=str(e)
            )
            return False

    @staticmethod
    def calculate_content_hash(content: str) -> str:
        """Calculate SHA-256 hash of file content for verification.

        :param content: File content to hash
        :type content: str
        :return: SHA-256 hash of the content
        :rtype: str
        """
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename by removing unsafe characters.

        :param filename: Original filename
        :type filename: str
        :return: Sanitized filename
        :rtype: str
        """
        # Remove or replace unsafe characters
        unsafe_chars = ['<', '>', ':', '"', '|', '?', '*', '\x00']
        sanitized = filename

        for char in unsafe_chars:
            sanitized = sanitized.replace(char, '_')

        # Remove leading/trailing whitespace and dots
        sanitized = sanitized.strip(' .')

        # Ensure it's not empty after sanitization
        if not sanitized:
            sanitized = "untitled"

        return sanitized

    @staticmethod
    def create_safe_backup_path(original_path: str, workspace_base: str) -> str:
        """Create a safe backup path within the workspace.

        :param original_path: Original file path
        :type original_path: str
        :param workspace_base: Base workspace directory
        :type workspace_base: str
        :return: Safe backup file path
        :rtype: str
        """
        try:
            original = Path(original_path)
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

            # Create backup directory within workspace
            backup_dir = Path(workspace_base) / "backups"
            backup_dir.mkdir(parents=True, exist_ok=True)

            # Generate backup filename
            backup_name = f"{original.stem}_{timestamp}{original.suffix}"
            backup_path = backup_dir / backup_name

            return str(backup_path)

        except Exception as e:
            logger.error(
                "backup_path_creation_failed",
                original_path=original_path,
                error=str(e)
            )
            # Fallback to simple timestamp-based backup
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            return f"{original_path}.backup_{timestamp}"

    @staticmethod
    def generate_operation_id() -> str:
        """Generate a unique operation ID for tracking.

        :return: Unique operation identifier
        :rtype: str
        """
        import uuid
        return str(uuid.uuid4())

    @staticmethod
    def is_text_file(file_path: str) -> bool:
        """Determine if a file path represents a text file.

        :param file_path: File path to check
        :type file_path: str
        :return: True if it's a text file, False otherwise
        :rtype: bool
        """
        text_extensions = {
            '.txt', '.md', '.rst', '.log', '.py', '.js', '.ts', '.html',
            '.css', '.xml', '.json', '.yaml', '.yml', '.ini', '.cfg',
            '.conf', '.sh', '.bat', '.sql', '.csv'
        }

        path = Path(file_path)
        return path.suffix.lower() in text_extensions

    @staticmethod
    def get_file_info(file_path: str) -> Dict[str, Any]:
        """Get comprehensive file information.

        :param file_path: Path to the file
        :type file_path: str
        :return: Dictionary with file information
        :rtype: Dict[str, Any]
        """
        try:
            path = Path(file_path)

            if not path.exists():
                return {
                    "exists": False,
                    "path": str(path),
                    "error": "File does not exist"
                }

            stat = path.stat()

            return {
                "exists": True,
                "path": str(path),
                "size_bytes": stat.st_size,
                "size_mb": stat.st_size / (1024 * 1024),
                "modified_time": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc),
                "created_time": datetime.fromtimestamp(stat.st_ctime, tz=timezone.utc),
                "is_file": path.is_file(),
                "is_directory": path.is_dir(),
                "extension": path.suffix,
                "is_text_file": FileSystemValidationUtils.is_text_file(str(path))
            }

        except Exception as e:
            return {
                "exists": False,
                "path": file_path,
                "error": str(e)
            }


# Export key classes and utilities
__all__ = [
    'FileOperation',
    'WorkspaceInfo',
    'FileSystemValidationUtils'
]