"""
File System Workspace Manager - Secure Workspace Operations and Management.

This module provides workspace management, security enforcement, and
environment setup for file system operations. It ensures agents operate
within secure boundaries while providing necessary file system capabilities.
"""

import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional

from app.core.logging import get_logger, PerformanceTimer
from .file_system_schema import (
    FileOperation,
    WorkspaceInfo,
    FileSystemValidationUtils
)

logger = get_logger(__name__)


class FileSystemWorkspaceManager:
    """Workspace manager providing secure environment setup and management.

    This manager handles workspace initialization, security enforcement,
    backup management, and operation tracking for file system operations.
    It provides a secure environment for agents to perform file operations
    while maintaining system security and operational integrity.

    Key Capabilities:
    - Secure workspace initialization and cleanup
    - Path validation and security enforcement
    - Backup creation and management
    - Operation history tracking and auditing
    - Permission validation and access control
    - Temporary file and directory management

    The manager ensures all file operations occur within secure boundaries
    while providing comprehensive monitoring and recovery capabilities.
    """

    def __init__(self, workspace_base: Optional[str] = None):
        """Initialize the workspace manager with configuration.

        :param workspace_base: Base directory for workspace operations
        :type workspace_base: Optional[str]
        """
        # Set default workspace to project directory if not specified
        if workspace_base is None:
            workspace_base = "/tmp/agent_workspace"

        self.workspace = WorkspaceInfo(
            base_path=workspace_base,
            allowed_extensions=[
                ".txt", ".md", ".json", ".yaml", ".yml", ".csv", ".log",
                ".py", ".js", ".ts", ".html", ".css", ".xml", ".ini"
            ],
            blocked_patterns=[
                "password", "secret", "key", "token", ".env", "config/production"
            ],
            max_file_size_mb=10.0,
            backup_enabled=True
        )

        self.operation_history: List[FileOperation] = []
        self.temp_dir = None

    async def initialize(self) -> None:
        """Initialize the workspace environment and create necessary directories.

        Sets up the workspace environment, creates necessary directories,
        and validates permissions for file operations.

        :raises RuntimeError: If workspace initialization fails
        """
        try:
            async with PerformanceTimer("initialize_workspace", async_mode=True):
                logger.info(
                    "workspace_initialization_started",
                    base_path=self.workspace.base_path
                )

                # Create workspace directory
                workspace_path = Path(self.workspace.base_path)
                workspace_path.mkdir(parents=True, exist_ok=True)

                # Create backup directory
                backup_dir = workspace_path / "backups"
                backup_dir.mkdir(exist_ok=True)

                # Create temporary directory for operations
                self.temp_dir = tempfile.mkdtemp(
                    prefix="agent_ops_",
                    dir=str(workspace_path)
                )

                # Validate permissions
                test_file = workspace_path / ".permission_test"
                try:
                    test_file.write_text("permission test")
                    test_file.unlink()
                except Exception as e:
                    raise RuntimeError(f"Workspace is not writable: {str(e)}")

                logger.info(
                    "workspace_initialization_completed",
                    base_path=self.workspace.base_path,
                    backup_dir=str(backup_dir),
                    temp_dir=self.temp_dir
                )

        except Exception as e:
            logger.error(
                "workspace_initialization_failed",
                base_path=self.workspace.base_path,
                error=str(e)
            )
            raise RuntimeError(f"Failed to initialize workspace: {str(e)}")

    async def cleanup(self) -> None:
        """Clean up temporary files and resources.

        Performs cleanup operations including temporary file removal
        and resource deallocation while preserving important workspace data.
        """
        try:
            async with PerformanceTimer("cleanup_workspace", async_mode=True):
                logger.info("workspace_cleanup_started")

                # Clean up temporary directory
                if self.temp_dir and os.path.exists(self.temp_dir):
                    shutil.rmtree(self.temp_dir)
                    logger.info("temp_directory_cleaned", temp_dir=self.temp_dir)

                # Clean up old backup files (keep last 50)
                await self._cleanup_old_backups(keep_count=50)

                logger.info("workspace_cleanup_completed")

        except Exception as e:
            logger.error(
                "workspace_cleanup_failed",
                error=str(e)
            )

    def validate_file_operation(self, file_path: str, content: Optional[str] = None) -> str:
        """Validate a file operation for security and compliance.

        Performs comprehensive validation of file operations including
        path security, content validation, and workspace compliance checks.

        :param file_path: Target file path for the operation
        :type file_path: str
        :param content: Optional file content to validate
        :type content: Optional[str]
        :return: Normalized and validated file path
        :rtype: str
        :raises ValueError: If validation fails
        :raises PermissionError: If operation is not permitted
        """
        try:
            # Normalize the path
            path = Path(file_path)

            # Convert relative paths to absolute within workspace
            if not path.is_absolute():
                path = Path(self.workspace.base_path) / path

            # Resolve the path and normalize
            normalized_path = str(path.resolve())

            # Validate path is within workspace
            if not self.workspace.is_path_allowed(normalized_path):
                raise PermissionError(f"File path not allowed: {file_path}")

            # Validate content if provided
            if content is not None:
                if not FileSystemValidationUtils.validate_file_content(
                    content, self.workspace.max_file_size_mb
                ):
                    raise ValueError("File content validation failed")

            logger.debug(
                "file_operation_validated",
                original_path=file_path,
                normalized_path=normalized_path
            )

            return normalized_path

        except (ValueError, PermissionError):
            raise
        except Exception as e:
            logger.error(
                "file_operation_validation_error",
                file_path=file_path,
                error=str(e)
            )
            raise ValueError(f"File operation validation failed: {str(e)}")

    async def create_backup(self, file_path: str) -> str:
        """Create a backup of an existing file before modification.

        Creates a backup copy of the specified file within the workspace
        backup directory with timestamp-based naming for version tracking.

        :param file_path: Path to the file to backup
        :type file_path: str
        :return: Path to the created backup file
        :rtype: str
        :raises FileNotFoundError: If the original file doesn't exist
        :raises RuntimeError: If backup creation fails
        """
        try:
            async with PerformanceTimer("create_file_backup", async_mode=True):
                source_path = Path(file_path)

                if not source_path.exists():
                    raise FileNotFoundError(f"Cannot backup non-existent file: {file_path}")

                # Generate backup path
                backup_path = FileSystemValidationUtils.create_safe_backup_path(
                    file_path, self.workspace.base_path
                )

                # Create backup directory if needed
                Path(backup_path).parent.mkdir(parents=True, exist_ok=True)

                # Copy file to backup location
                shutil.copy2(str(source_path), backup_path)

                # Verify backup was created successfully
                if not Path(backup_path).exists():
                    raise RuntimeError("Backup file was not created successfully")

                logger.info(
                    "file_backup_created",
                    original_file=file_path,
                    backup_file=backup_path,
                    backup_size=Path(backup_path).stat().st_size
                )

                return backup_path

        except (FileNotFoundError, RuntimeError):
            raise
        except Exception as e:
            logger.error(
                "file_backup_creation_failed",
                file_path=file_path,
                error=str(e)
            )
            raise RuntimeError(f"Failed to create backup: {str(e)}")

    def add_operation_to_history(self, operation: FileOperation) -> None:
        """Add an operation to the history with size management.

        :param operation: File operation to add to history
        :type operation: FileOperation
        """
        self.operation_history.append(operation)

        # Keep only the most recent 1000 operations
        if len(self.operation_history) > 1000:
            self.operation_history = self.operation_history[-1000:]

        logger.debug(
            "operation_added_to_history",
            operation_id=operation.operation_id,
            operation_type=operation.operation_type,
            file_path=operation.file_path,
            history_size=len(self.operation_history)
        )

    def get_operation_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent file operations history.

        :param limit: Maximum number of operations to return
        :type limit: int
        :return: List of operation dictionaries
        :rtype: List[Dict[str, Any]]
        """
        recent_operations = self.operation_history[-limit:] if limit > 0 else self.operation_history
        return [op.dict() for op in reversed(recent_operations)]

    def get_workspace_info(self) -> Dict[str, Any]:
        """Get comprehensive workspace information.

        :return: Dictionary with workspace details and statistics
        :rtype: Dict[str, Any]
        """
        try:
            workspace_path = Path(self.workspace.base_path)

            # Calculate workspace size
            total_size = 0
            file_count = 0

            if workspace_path.exists():
                for file_path in workspace_path.rglob('*'):
                    if file_path.is_file():
                        try:
                            total_size += file_path.stat().st_size
                            file_count += 1
                        except (OSError, PermissionError):
                            continue

            return {
                "base_path": self.workspace.base_path,
                "exists": workspace_path.exists(),
                "is_writable": os.access(str(workspace_path), os.W_OK) if workspace_path.exists() else False,
                "total_files": file_count,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "allowed_extensions": self.workspace.allowed_extensions,
                "blocked_patterns": self.workspace.blocked_patterns,
                "max_file_size_mb": self.workspace.max_file_size_mb,
                "backup_enabled": self.workspace.backup_enabled,
                "operation_history_count": len(self.operation_history),
                "temp_dir": self.temp_dir,
                "created_at": self.workspace.created_at
            }

        except Exception as e:
            logger.error(
                "workspace_info_retrieval_failed",
                error=str(e)
            )
            return {
                "base_path": self.workspace.base_path,
                "error": str(e)
            }

    async def _cleanup_old_backups(self, keep_count: int = 50) -> None:
        """Clean up old backup files to manage disk space.

        :param keep_count: Number of recent backups to keep
        :type keep_count: int
        """
        try:
            backup_dir = Path(self.workspace.base_path) / "backups"

            if not backup_dir.exists():
                return

            # Get all backup files sorted by modification time
            backup_files = []
            for backup_file in backup_dir.iterdir():
                if backup_file.is_file():
                    backup_files.append((backup_file.stat().st_mtime, backup_file))

            # Sort by modification time (newest first)
            backup_files.sort(reverse=True)

            # Remove old backups beyond keep_count
            files_removed = 0
            for _, backup_file in backup_files[keep_count:]:
                try:
                    backup_file.unlink()
                    files_removed += 1
                except OSError as e:
                    logger.warning(
                        "backup_file_removal_failed",
                        backup_file=str(backup_file),
                        error=str(e)
                    )

            if files_removed > 0:
                logger.info(
                    "old_backups_cleaned",
                    files_removed=files_removed,
                    kept_count=min(keep_count, len(backup_files))
                )

        except Exception as e:
            logger.error(
                "backup_cleanup_failed",
                error=str(e)
            )


# Export the main workspace manager class
__all__ = [
    'FileSystemWorkspaceManager'
]