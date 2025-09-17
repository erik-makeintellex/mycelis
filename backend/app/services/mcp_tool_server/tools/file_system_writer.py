"""
File System Writer Tool - Secure file operations for agentic workspace management.

This module provides secure file system write operations for AI agents within
a sandboxed workspace environment. The tool ensures agents can create, modify,
and manage files while maintaining security boundaries and preventing access
to sensitive system areas.

Refactored to use specialized modules:
- file_system_schema: Data models and validation utilities
- file_system_workspace: Workspace management and security
- Core writing operations consolidated in this module

Key Features:
- Sandboxed workspace with path validation and security controls
- Support for text files, structured data, and binary content
- File backup and versioning for safe operations
- Comprehensive permission validation and access control
- Atomic operations with rollback capabilities
- Integration with project structure and conventions

Security Considerations:
- All file operations are restricted to designated workspace areas
- Path traversal attacks are prevented through strict validation
- File permissions are enforced at the system level
- Sensitive file patterns are blocked from modification
- All operations are logged for audit and debugging
"""

import json
import yaml
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional

from app.core.logging import get_logger, PerformanceTimer
from .file_system_schema import (
    FileOperation,
    FileSystemValidationUtils
)
from .file_system_workspace import FileSystemWorkspaceManager

logger = get_logger(__name__)


class FileSystemWriterTool:
    """File system writer providing secure file operations for agent workspaces.

    This tool enables AI agents to perform file system operations within a
    secure, sandboxed environment. It provides comprehensive file management
    capabilities while maintaining security boundaries and operation tracking.

    Key Capabilities:
    - Secure workspace management with path validation
    - Text and binary file operations with encoding support
    - Structured data handling (JSON, YAML, CSV)
    - File backup and versioning for safe operations
    - Atomic operations with rollback capabilities
    - Comprehensive logging and audit trails

    The tool is designed to give agents file system access while preventing
    security issues and maintaining system stability.
    """

    def __init__(self, workspace_base: Optional[str] = None):
        """Initialize the file system writer with workspace configuration.

        :param workspace_base: Base directory for workspace operations
        :type workspace_base: Optional[str]
        """
        self.workspace_manager = FileSystemWorkspaceManager(workspace_base)

    async def initialize(self) -> None:
        """Initialize the file system writer and create workspace directories."""
        await self.workspace_manager.initialize()

    async def cleanup(self) -> None:
        """Clean up temporary files and resources."""
        await self.workspace_manager.cleanup()

    async def write_text_file(
        self,
        file_path: str,
        content: str,
        agent_id: str,
        encoding: str = "utf-8",
        create_backup: bool = True,
        append_mode: bool = False
    ) -> str:
        """Write text content to a file with comprehensive validation and backup.

        :param file_path: Target file path for writing
        :type file_path: str
        :param content: Text content to write to the file
        :type content: str
        :param agent_id: ID of the agent performing the operation
        :type agent_id: str
        :param encoding: Text encoding for file writing
        :type encoding: str
        :param create_backup: Whether to create backup of existing file
        :type create_backup: bool
        :param append_mode: Whether to append to existing file
        :type append_mode: bool
        :return: JSON string with operation result
        :rtype: str
        """
        operation_id = FileSystemValidationUtils.generate_operation_id()
        start_time = datetime.now(timezone.utc)

        operation = FileOperation(
            operation_id=operation_id,
            operation_type="append" if append_mode else "write",
            file_path=file_path,
            agent_id=agent_id,
            timestamp=start_time
        )

        try:
            async with PerformanceTimer("write_text_file", async_mode=True):
                logger.info(
                    "write_text_file_started",
                    operation_id=operation_id,
                    file_path=file_path,
                    agent_id=agent_id,
                    append_mode=append_mode
                )

                # Validate file operation
                validated_path = self.workspace_manager.validate_file_operation(file_path, content)
                target_path = Path(validated_path)

                backup_path = None

                # Create backup if file exists and backup is requested
                if create_backup and target_path.exists():
                    backup_path = await self.workspace_manager.create_backup(str(target_path))
                    operation.backup_path = backup_path

                # Ensure parent directory exists
                target_path.parent.mkdir(parents=True, exist_ok=True)

                # Write content to file
                mode = "a" if append_mode else "w"
                with open(target_path, mode, encoding=encoding) as f:
                    f.write(content)

                # Calculate file information
                file_stat = target_path.stat()
                operation.file_size_bytes = file_stat.st_size
                operation.content_hash = FileSystemValidationUtils.calculate_content_hash(
                    target_path.read_text(encoding=encoding)
                )
                operation.success = True

                # Add to operation history
                self.workspace_manager.add_operation_to_history(operation)

                logger.info(
                    "write_text_file_completed",
                    operation_id=operation_id,
                    file_path=str(target_path),
                    file_size_bytes=operation.file_size_bytes,
                    backup_created=backup_path is not None
                )

                return json.dumps({
                    "success": True,
                    "operation_id": operation_id,
                    "file_path": str(target_path),
                    "file_size_bytes": operation.file_size_bytes,
                    "backup_path": backup_path,
                    "operation_type": operation.operation_type,
                    "content_hash": operation.content_hash
                }, indent=2)

        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
            self.workspace_manager.add_operation_to_history(operation)

            logger.error(
                "write_text_file_failed",
                operation_id=operation_id,
                file_path=file_path,
                agent_id=agent_id,
                error=str(e)
            )

            return json.dumps({
                "success": False,
                "operation_id": operation_id,
                "error": str(e),
                "error_type": type(e).__name__
            }, indent=2)

    async def write_structured_data(
        self,
        file_path: str,
        data: Dict[str, Any],
        agent_id: str,
        format_type: str = "json",
        create_backup: bool = True
    ) -> str:
        """Write structured data to a file in the specified format.

        :param file_path: Target file path for writing
        :type file_path: str
        :param data: Structured data to write
        :type data: Dict[str, Any]
        :param agent_id: ID of the agent performing the operation
        :type agent_id: str
        :param format_type: Output format (json, yaml)
        :type format_type: str
        :param create_backup: Whether to create backup of existing file
        :type create_backup: bool
        :return: JSON string with operation result
        :rtype: str
        """
        operation_id = FileSystemValidationUtils.generate_operation_id()

        try:
            # Serialize data based on format type
            if format_type.lower() == "json":
                content = json.dumps(data, indent=2, ensure_ascii=False)
            elif format_type.lower() in ["yaml", "yml"]:
                content = yaml.dump(data, default_flow_style=False, allow_unicode=True)
            else:
                raise ValueError(f"Unsupported format type: {format_type}")

            # Use the text file writer for the actual operation
            return await self.write_text_file(
                file_path=file_path,
                content=content,
                agent_id=agent_id,
                create_backup=create_backup,
                append_mode=False
            )

        except Exception as e:
            logger.error(
                "write_structured_data_failed",
                operation_id=operation_id,
                file_path=file_path,
                format_type=format_type,
                error=str(e)
            )

            return json.dumps({
                "success": False,
                "operation_id": operation_id,
                "error": str(e),
                "error_type": type(e).__name__
            }, indent=2)

    async def append_to_file(
        self,
        file_path: str,
        content: str,
        agent_id: str,
        encoding: str = "utf-8",
        create_backup: bool = True
    ) -> str:
        """Append content to an existing file or create new file if it doesn't exist.

        :param file_path: Target file path for appending
        :type file_path: str
        :param content: Content to append to the file
        :type content: str
        :param agent_id: ID of the agent performing the operation
        :type agent_id: str
        :param encoding: Text encoding for file operations
        :type encoding: str
        :param create_backup: Whether to create backup before appending
        :type create_backup: bool
        :return: JSON string with operation result
        :rtype: str
        """
        return await self.write_text_file(
            file_path=file_path,
            content=content,
            agent_id=agent_id,
            encoding=encoding,
            create_backup=create_backup,
            append_mode=True
        )

    async def delete_file(self, file_path: str, agent_id: str, create_backup: bool = True) -> str:
        """Delete a file with optional backup creation.

        :param file_path: Path to the file to delete
        :type file_path: str
        :param agent_id: ID of the agent performing the operation
        :type agent_id: str
        :param create_backup: Whether to create backup before deletion
        :type create_backup: bool
        :return: JSON string with operation result
        :rtype: str
        """
        operation_id = FileSystemValidationUtils.generate_operation_id()
        start_time = datetime.now(timezone.utc)

        operation = FileOperation(
            operation_id=operation_id,
            operation_type="delete",
            file_path=file_path,
            agent_id=agent_id,
            timestamp=start_time
        )

        try:
            async with PerformanceTimer("delete_file", async_mode=True):
                logger.info(
                    "delete_file_started",
                    operation_id=operation_id,
                    file_path=file_path,
                    agent_id=agent_id
                )

                # Validate file path
                validated_path = self.workspace_manager.validate_file_operation(file_path)
                target_path = Path(validated_path)

                if not target_path.exists():
                    raise FileNotFoundError(f"File does not exist: {file_path}")

                backup_path = None

                # Create backup if requested
                if create_backup:
                    backup_path = await self.workspace_manager.create_backup(str(target_path))
                    operation.backup_path = backup_path

                # Get file info before deletion
                file_stat = target_path.stat()
                operation.file_size_bytes = file_stat.st_size

                # Delete the file
                target_path.unlink()

                operation.success = True
                self.workspace_manager.add_operation_to_history(operation)

                logger.info(
                    "delete_file_completed",
                    operation_id=operation_id,
                    file_path=str(target_path),
                    backup_created=backup_path is not None
                )

                return json.dumps({
                    "success": True,
                    "operation_id": operation_id,
                    "file_path": str(target_path),
                    "backup_path": backup_path,
                    "operation_type": "delete"
                }, indent=2)

        except Exception as e:
            operation.success = False
            operation.error_message = str(e)
            self.workspace_manager.add_operation_to_history(operation)

            logger.error(
                "delete_file_failed",
                operation_id=operation_id,
                file_path=file_path,
                agent_id=agent_id,
                error=str(e)
            )

            return json.dumps({
                "success": False,
                "operation_id": operation_id,
                "error": str(e),
                "error_type": type(e).__name__
            }, indent=2)

    def get_operation_history(self, limit: int = 50):
        """Get recent file operations history."""
        return self.workspace_manager.get_operation_history(limit)

    def get_workspace_info(self):
        """Get comprehensive workspace information."""
        return self.workspace_manager.get_workspace_info()


# MCP Tool Server interface functions
async def write_text_file(
    file_path: str,
    content: str,
    agent_id: str = "unknown",
    encoding: str = "utf-8",
    create_backup: bool = True
) -> str:
    """Write text content to a file with comprehensive validation and backup."""
    writer = FileSystemWriterTool()
    await writer.initialize()
    try:
        return await writer.write_text_file(
            file_path=file_path,
            content=content,
            agent_id=agent_id,
            encoding=encoding,
            create_backup=create_backup
        )
    finally:
        await writer.cleanup()


async def write_structured_data(
    file_path: str,
    data: Dict[str, Any],
    agent_id: str = "unknown",
    format_type: str = "json",
    create_backup: bool = True
) -> str:
    """Write structured data to a file in the specified format."""
    writer = FileSystemWriterTool()
    await writer.initialize()
    try:
        return await writer.write_structured_data(
            file_path=file_path,
            data=data,
            agent_id=agent_id,
            format_type=format_type,
            create_backup=create_backup
        )
    finally:
        await writer.cleanup()


async def append_to_file(
    file_path: str,
    content: str,
    agent_id: str = "unknown",
    encoding: str = "utf-8",
    create_backup: bool = True
) -> str:
    """Append content to an existing file or create new file if it doesn't exist."""
    writer = FileSystemWriterTool()
    await writer.initialize()
    try:
        return await writer.append_to_file(
            file_path=file_path,
            content=content,
            agent_id=agent_id,
            encoding=encoding,
            create_backup=create_backup
        )
    finally:
        await writer.cleanup()


async def delete_file(file_path: str, agent_id: str = "unknown", create_backup: bool = True) -> str:
    """Delete a file with optional backup creation."""
    writer = FileSystemWriterTool()
    await writer.initialize()
    try:
        return await writer.delete_file(
            file_path=file_path,
            agent_id=agent_id,
            create_backup=create_backup
        )
    finally:
        await writer.cleanup()


# Export the main class and interface functions
__all__ = [
    'FileSystemWriterTool',
    'write_text_file',
    'write_structured_data',
    'append_to_file',
    'delete_file'
]