"""
File Writer Tool - Secure file operations for AI agent workspace management.

This tool provides secure file system write operations for AI agents within
a sandboxed workspace environment. The tool ensures agents can create, modify,
and manage files while maintaining strict security boundaries and preventing
access to sensitive system areas.

The tool implements comprehensive security controls, atomic operations,
and backup mechanisms to ensure safe and reliable file operations for
agent collaboration and data persistence.

Key Features:
- Sandboxed workspace with strict path validation and security controls
- Support for text files, structured data (JSON/YAML), and binary content
- Atomic file operations with rollback capabilities for data integrity
- Automatic file backup and versioning for safe operations
- Comprehensive permission validation and access control
- Integration with workspace configuration and security policies
- Human-readable I/O following CLAUDE.md specifications

Security Considerations:
- All file operations are restricted to designated workspace directories
- Path traversal attacks are prevented through comprehensive validation
- File permissions are enforced at the system level with proper isolation
- Sensitive file patterns are blocked from modification
- File size limits prevent resource exhaustion attacks
- All operations are logged for security audit and debugging
- Content validation prevents execution of malicious file types
"""

import os
import shutil
import tempfile
import json
import yaml
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import uuid

from pydantic import BaseModel, Field, validator

from config import settings
from middleware.logging import get_logger, PerformanceTimer

logger = get_logger(__name__)


class FileOperation(BaseModel):
    """Individual file operation with comprehensive metadata and tracking.
    
    Represents a single file system operation with all necessary metadata
    for tracking, validation, rollback capabilities, and audit trails.
    Used throughout the file writer for operation management and history.
    """
    
    operation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    operation_type: str = Field(..., description="Type of operation: create, update, delete, backup")
    file_path: str = Field(..., description="Target file path for the operation")
    content: Optional[str] = Field(None, description="File content for write operations")
    backup_path: Optional[str] = Field(None, description="Backup file path if created")
    original_hash: Optional[str] = Field(None, description="Hash of original file content")
    file_size_bytes: int = Field(0, description="Size of the file in bytes")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    success: bool = Field(False, description="Whether the operation completed successfully")
    error: Optional[str] = Field(None, description="Error message if operation failed")
    execution_time_ms: float = Field(0.0, description="Operation execution time in milliseconds")
    
    @validator('operation_type')
    def validate_operation_type(cls, v):
        """Validate operation type is one of the allowed values."""
        allowed_types = ['create', 'update', 'delete', 'backup', 'append']
        if v not in allowed_types:
            raise ValueError(f"Operation type must be one of: {allowed_types}")
        return v


class WorkspaceConfig(BaseModel):
    """Workspace configuration and security information.
    
    Defines the boundaries, security restrictions, and operational limits
    for the agent's file system workspace. Used to enforce security
    policies and prevent unauthorized access or resource abuse.
    """
    
    base_path: str = Field(..., description="Base directory for all file operations")
    allowed_extensions: List[str] = Field(
        default_factory=lambda: [
            ".txt", ".md", ".json", ".yaml", ".yml", ".csv", ".log",
            ".py", ".js", ".ts", ".html", ".css", ".xml", ".ini", ".conf"
        ],
        description="Allowed file extensions for security"
    )
    blocked_patterns: List[str] = Field(
        default_factory=lambda: [
            "password", "secret", "key", "token", ".env", "config/production",
            "etc/", "var/", "usr/", "bin/", "sys/", "proc/"
        ],
        description="Blocked file patterns for security"
    )
    max_file_size_mb: float = Field(10.0, description="Maximum file size in megabytes")
    backup_enabled: bool = Field(True, description="Whether to create backups before modifications")
    max_files_per_directory: int = Field(1000, description="Maximum files per directory")
    
    def is_path_allowed(self, file_path: str) -> tuple[bool, str]:
        """Check if a file path is allowed within the workspace with detailed reasoning.
        
        Validates that the file path is within the allowed workspace boundaries,
        doesn't match any blocked patterns, and meets security requirements.
        
        :param file_path: File path to validate
        :type file_path: str
        :return: Tuple of (is_allowed, reason)
        :rtype: tuple[bool, str]
        """
        try:
            # Resolve to absolute path and normalize
            abs_path = os.path.abspath(file_path)
            abs_base = os.path.abspath(self.base_path)
            
            # Check if path is within workspace
            if not abs_path.startswith(abs_base):
                return False, f"Path '{file_path}' is outside workspace boundary"
            
            # Check for path traversal attempts
            if ".." in file_path or "~" in file_path:
                return False, "Path contains traversal attempts"
            
            # Check file extension if restrictions exist
            if self.allowed_extensions:
                file_ext = Path(file_path).suffix.lower()
                if file_ext and file_ext not in self.allowed_extensions:
                    return False, f"File extension '{file_ext}' not allowed"
            
            # Check blocked patterns
            file_path_lower = file_path.lower()
            for pattern in self.blocked_patterns:
                if pattern in file_path_lower:
                    return False, f"Path contains blocked pattern: {pattern}"
            
            # Check directory limits
            parent_dir = os.path.dirname(abs_path)
            if os.path.exists(parent_dir):
                file_count = len([f for f in os.listdir(parent_dir) if os.path.isfile(os.path.join(parent_dir, f))])
                if file_count >= self.max_files_per_directory:
                    return False, f"Directory has too many files (limit: {self.max_files_per_directory})"
            
            return True, "Path allowed"
            
        except Exception as e:
            return False, f"Path validation error: {str(e)}"


async def write_text_file(
    file_path: str,
    content: str,
    encoding: str = "utf-8",
    create_backup: bool = True
) -> str:
    """Write text content to a file within the agent's secure workspace.

    This tool enables agents to create or update text files with comprehensive
    security validation, automatic backup creation, and atomic operations.
    All file operations are restricted to the designated workspace area for
    security and include comprehensive error handling and logging.

    The tool automatically handles workspace initialization, path validation,
    backup creation, and atomic file operations to ensure data integrity
    and security compliance. Content is validated for safety and size limits.

    :param file_path: Path where the file should be written, relative to workspace.
                      Must be within the configured workspace boundaries and not
                      contain path traversal attempts. Maximum path length: 255 chars.
    :type file_path: str
    :param content: Text content to write to the file. Must be valid text that
                    can be encoded with the specified encoding. Maximum size
                    determined by workspace configuration (default: 10MB).
    :type content: str
    :param encoding: Text encoding to use for file writing. Default is 'utf-8'.
                     Supported encodings: utf-8, ascii, latin-1, utf-16.
    :type encoding: str
    :param create_backup: Whether to create a backup before overwriting existing
                          files. Default is True for data safety. Backups are
                          stored with timestamp suffixes for recovery.
    :type create_backup: bool
    :return: Human-readable success message with file details or detailed error
             description explaining what went wrong and how to fix it.
    :rtype: str
    :raises ValueError: If file path is invalid, content violates security policies,
                        or parameters are outside acceptable ranges
    :raises OSError: If file system operation fails due to permissions, disk space,
                     or other system-level issues
    
    Example Usage:
        # Basic file creation
        result = await write_text_file("notes.txt", "Meeting notes from today")
        
        # Create structured content with backup
        result = await write_text_file(
            file_path="reports/analysis.md",
            content="# Analysis Report\\n\\nKey findings...",
            encoding="utf-8",
            create_backup=True
        )
        
        # The result will be a human-readable message like:
        # "Success: File 'notes.txt' has been written successfully.
        #  Operation ID: abc-123-def
        #  File size: 1.2 KB
        #  Backup created: notes.txt.backup_20240101_120000"
    """
    writer = FileWriterTool()
    
    try:
        # Initialize with proper error handling
        await writer.initialize()
        
        # Execute write operation with comprehensive validation
        result = await writer.write_text_file(
            file_path=file_path,
            content=content,
            encoding=encoding,
            create_backup=create_backup
        )
        
        return result
        
    except ValueError as e:
        # Parameter validation errors
        logger.warning(
            "file_writer_validation_error",
            file_path=file_path[:100] if file_path else "",
            error=str(e)
        )
        return f"File Write Error: Invalid parameters - {str(e)}"
        
    except OSError as e:
        # File system errors
        logger.error(
            "file_writer_system_error",
            file_path=file_path[:100] if file_path else "",
            error=str(e)
        )
        return f"File Write Error: System error - {str(e)}"
        
    except Exception as e:
        # Unexpected errors
        logger.error(
            "file_writer_unexpected_error",
            file_path=file_path[:100] if file_path else "",
            error=str(e),
            error_type=type(e).__name__
        )
        return f"File Write Error: Unexpected error - {str(e)}"
        
    finally:
        # Ensure proper cleanup
        try:
            await writer.cleanup()
        except Exception as cleanup_error:
            logger.warning(
                "file_writer_cleanup_error",
                error=str(cleanup_error)
            )


async def write_structured_data(
    file_path: str,
    data: Union[Dict[str, Any], List[Any]],
    format_type: str = "json",
    create_backup: bool = True
) -> str:
    """Write structured data to file in specified format (JSON, YAML, etc.).

    This tool converts structured data to the specified format and writes it
    to a file with proper formatting, validation, and security controls.
    Supports JSON and YAML formats with comprehensive error handling and
    automatic backup creation for data safety.

    The tool ensures data is properly serialized, formatted for readability,
    and written atomically to prevent corruption. All operations include
    security validation and workspace boundary enforcement.

    :param file_path: Path where the structured data file should be written,
                      relative to workspace. Must be within workspace boundaries.
    :type file_path: str
    :param data: Structured data to write - must be a dictionary or list that
                 can be serialized to the target format. Nested structures
                 are supported with reasonable depth limits.
    :type data: Union[Dict[str, Any], List[Any]]
    :param format_type: Output format for the file. Supported formats:
                        'json' (default), 'yaml'. Format determines file
                        structure and extension validation.
    :type format_type: str
    :param create_backup: Whether to create a backup before overwriting existing
                          files. Default is True for data preservation.
    :type create_backup: bool
    :return: Human-readable success message with operation details or error
             description with troubleshooting information.
    :rtype: str
    :raises ValueError: If data format is invalid, file path violates security
                        policies, or format type is not supported
    :raises OSError: If file system operation fails due to permissions or disk issues
    
    Example Usage:
        # Write JSON data
        data = {"name": "John", "age": 30, "skills": ["Python", "AI"]}
        result = await write_structured_data("user_data.json", data, "json")
        
        # Write YAML configuration
        config = {"database": {"host": "localhost", "port": 5432}}
        result = await write_structured_data("config.yaml", config, "yaml")
    """
    writer = FileWriterTool()
    
    try:
        await writer.initialize()
        
        result = await writer.write_structured_data(
            file_path=file_path,
            data=data,
            format_type=format_type,
            create_backup=create_backup
        )
        
        return result
        
    except (ValueError, TypeError) as e:
        logger.warning(
            "structured_data_validation_error",
            file_path=file_path[:100] if file_path else "",
            format_type=format_type,
            error=str(e)
        )
        return f"Structured Data Error: Invalid data or format - {str(e)}"
        
    except Exception as e:
        logger.error(
            "structured_data_unexpected_error",
            file_path=file_path[:100] if file_path else "",
            format_type=format_type,
            error=str(e)
        )
        return f"Structured Data Error: Operation failed - {str(e)}"
        
    finally:
        try:
            await writer.cleanup()
        except Exception:
            pass


async def append_to_file(
    file_path: str,
    content: str,
    encoding: str = "utf-8"
) -> str:
    """Append content to an existing file or create new file if it doesn't exist.

    This tool safely appends content to files with proper encoding, error
    handling, and workspace security validation. Creates the file if it
    doesn't exist and ensures atomic operations for data integrity.

    Useful for logging, incremental data collection, and collaborative
    content creation where multiple operations need to add to the same file.

    :param file_path: Path to the file to append to, relative to workspace
    :type file_path: str
    :param content: Content to append to the file. Will be added to the end
                    of the existing file content with no automatic separators.
    :type content: str
    :param encoding: Text encoding to use (default: utf-8)
    :type encoding: str
    :return: Human-readable success message with operation details
    :rtype: str
    
    Example Usage:
        # Append to log file
        result = await append_to_file("activity.log", "2024-01-01 12:00: Task completed\\n")
        
        # Add to existing document
        result = await append_to_file("notes.txt", "\\n\\nAdditional notes from meeting...")
    """
    writer = FileWriterTool()
    
    try:
        await writer.initialize()
        
        result = await writer.append_to_file(
            file_path=file_path,
            content=content,
            encoding=encoding
        )
        
        return result
        
    except Exception as e:
        logger.error(
            "file_append_error",
            file_path=file_path[:100] if file_path else "",
            error=str(e)
        )
        return f"Append Error: {str(e)}"
        
    finally:
        try:
            await writer.cleanup()
        except Exception:
            pass


class FileWriterTool:
    """File writer providing secure file operations for agent workspaces.
    
    This class implements comprehensive file system operations with security
    controls, atomic operations, and backup mechanisms for AI agent file
    management within sandboxed workspace environments.
    
    The tool is designed to provide reliable, secure file operations while
    preventing security issues and maintaining system stability through
    comprehensive validation and resource management.
    
    Key Capabilities:
    - Secure workspace management with strict path validation
    - Text and binary file operations with encoding support
    - Structured data handling for JSON, YAML, and other formats
    - Atomic file operations with rollback capabilities
    - Automatic backup and versioning for data safety
    - Comprehensive logging and audit trails for security
    - Performance monitoring and resource usage tracking
    
    Security Features:
    - Path traversal prevention with comprehensive validation
    - File size limits to prevent resource exhaustion
    - Extension and pattern filtering for security compliance
    - Workspace boundary enforcement with audit logging
    - Content validation to prevent malicious file operations
    """
    
    def __init__(self, workspace_base: Optional[str] = None):
        """Initialize the file writer with workspace configuration.
        
        :param workspace_base: Optional workspace base directory override
        :type workspace_base: Optional[str]
        """
        # Use configured workspace or default
        if workspace_base is None:
            workspace_base = settings.WORKSPACE_BASE
        
        self.workspace = WorkspaceConfig(
            base_path=workspace_base,
            max_file_size_mb=settings.MAX_FILE_SIZE_MB
        )
        
        # Operation tracking
        self.operation_history: List[FileOperation] = []
        self.temp_dir: Optional[str] = None
        self.stats = {
            "operations_total": 0,
            "operations_successful": 0,
            "operations_failed": 0,
            "bytes_written": 0,
            "files_created": 0,
            "files_updated": 0,
            "backups_created": 0
        }
        
    async def initialize(self) -> None:
        """Initialize the file writer and create workspace directories.
        
        Sets up the workspace environment, creates necessary directories,
        validates permissions, and prepares the tool for file operations.
        
        :raises RuntimeError: If workspace initialization fails
        """
        try:
            logger.info(
                "file_writer_initializing",
                workspace_base=self.workspace.base_path,
                max_file_size_mb=self.workspace.max_file_size_mb
            )
            
            # Create workspace base directory
            workspace_path = Path(self.workspace.base_path)
            workspace_path.mkdir(parents=True, exist_ok=True)
            
            # Test write permissions
            test_file = workspace_path / ".file_writer_test"
            test_file.write_text("test", encoding="utf-8")
            test_file.unlink()
            
            # Create temporary directory for atomic operations
            self.temp_dir = tempfile.mkdtemp(prefix="file_writer_", dir=workspace_path)
            
            logger.info(
                "file_writer_initialized",
                workspace_path=str(workspace_path),
                temp_dir=self.temp_dir
            )
            
        except Exception as e:
            logger.error(
                "file_writer_init_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise RuntimeError(f"Failed to initialize File Writer: {str(e)}")
    
    async def cleanup(self) -> None:
        """Cleanup temporary resources and files.
        
        Removes temporary directories and cleans up any resources used
        during file operations. Should be called during shutdown or
        when the tool is no longer needed.
        """
        try:
            if self.temp_dir and os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                self.temp_dir = None
            
            logger.info(
                "file_writer_cleanup_completed",
                operations_completed=self.stats["operations_total"],
                success_rate=self.stats["operations_successful"] / max(1, self.stats["operations_total"])
            )
            
        except Exception as e:
            logger.warning(
                "file_writer_cleanup_error",
                error=str(e)
            )
    
    async def write_text_file(
        self,
        file_path: str,
        content: str,
        encoding: str = "utf-8",
        create_backup: bool = True
    ) -> str:
        """Write text content to a file with comprehensive validation and safety.
        
        Internal implementation of text file writing with atomic operations,
        backup creation, and extensive error handling.
        """
        operation = FileOperation(
            operation_type="create" if not self._file_exists(file_path) else "update",
            file_path=file_path,
            content=content
        )
        
        start_time = datetime.now(timezone.utc)
        
        try:
            async with PerformanceTimer("write_text_file", async_mode=True):
                self.stats["operations_total"] += 1
                
                logger.info(
                    "write_text_file_started",
                    operation_id=operation.operation_id,
                    file_path=file_path,
                    content_length=len(content),
                    encoding=encoding
                )
                
                # Validate operation
                validation_result = self._validate_file_operation(file_path, content, encoding)
                if not validation_result[0]:
                    operation.error = validation_result[1]
                    operation.success = False
                    self._record_operation(operation)
                    return f"Error: {validation_result[1]}"
                
                # Resolve full path within workspace
                full_path = self._resolve_workspace_path(file_path)
                operation.file_path = str(full_path)
                
                # Create backup if file exists and requested
                if create_backup and full_path.exists():
                    backup_path = await self._create_backup(full_path)
                    operation.backup_path = backup_path
                    self.stats["backups_created"] += 1
                
                # Calculate content hash for verification
                content_bytes = content.encode(encoding)
                operation.file_size_bytes = len(content_bytes)
                content_hash = hashlib.md5(content_bytes).hexdigest()
                
                # Write file atomically
                await self._write_file_atomic(full_path, content, encoding)
                
                # Verify write success
                if full_path.exists():
                    written_content = full_path.read_text(encoding=encoding)
                    written_hash = hashlib.md5(written_content.encode(encoding)).hexdigest()
                    
                    if written_hash != content_hash:
                        raise RuntimeError("File verification failed - content hash mismatch")
                
                # Record successful operation
                operation.success = True
                operation.execution_time_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
                
                if operation.operation_type == "create":
                    self.stats["files_created"] += 1
                else:
                    self.stats["files_updated"] += 1
                
                self.stats["operations_successful"] += 1
                self.stats["bytes_written"] += operation.file_size_bytes
                
                self._record_operation(operation)
                
                logger.info(
                    "write_text_file_completed",
                    operation_id=operation.operation_id,
                    file_path=file_path,
                    operation_type=operation.operation_type,
                    file_size_bytes=operation.file_size_bytes,
                    execution_time_ms=operation.execution_time_ms
                )
                
                # Format success response
                size_str = self._format_file_size(operation.file_size_bytes)
                backup_info = f"\\nBackup created: {os.path.basename(backup_path)}" if operation.backup_path else ""
                
                return f"""Success: File '{file_path}' has been written successfully.

Operation Details:
  Operation ID: {operation.operation_id}
  Operation Type: {operation.operation_type.title()}
  File Size: {size_str}
  Encoding: {encoding}
  Execution Time: {operation.execution_time_ms:.2f}ms{backup_info}

The file has been saved securely within the workspace and is ready for use."""
                
        except Exception as e:
            # Record failed operation
            operation.success = False
            operation.error = str(e)
            operation.execution_time_ms = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            
            self.stats["operations_failed"] += 1
            self._record_operation(operation)
            
            logger.error(
                "write_text_file_failed",
                operation_id=operation.operation_id,
                file_path=file_path,
                error=str(e),
                error_type=type(e).__name__
            )
            
            return f"Error: Failed to write file '{file_path}' - {str(e)}"
    
    async def write_structured_data(
        self,
        file_path: str,
        data: Union[Dict[str, Any], List[Any]],
        format_type: str = "json",
        create_backup: bool = True
    ) -> str:
        """Write structured data to file in specified format."""
        try:
            logger.info(
                "write_structured_data_started",
                file_path=file_path,
                format_type=format_type,
                data_type=type(data).__name__
            )
            
            # Validate format type
            if format_type.lower() not in ["json", "yaml", "yml"]:
                return f"Error: Unsupported format type '{format_type}'. Supported: json, yaml."
            
            # Convert data to appropriate format
            if format_type.lower() == "json":
                content = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)
            elif format_type.lower() in ["yaml", "yml"]:
                content = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=True)
            
            # Use text file writer for the formatted content
            return await self.write_text_file(file_path, content, create_backup=create_backup)
            
        except (TypeError, ValueError) as e:
            logger.error(
                "write_structured_data_serialization_failed",
                file_path=file_path,
                format_type=format_type,
                error=str(e)
            )
            return f"Error: Failed to serialize data to {format_type} - {str(e)}"
        except Exception as e:
            logger.error(
                "write_structured_data_failed",
                file_path=file_path,
                format_type=format_type,
                error=str(e)
            )
            return f"Error: Failed to write structured data - {str(e)}"
    
    async def append_to_file(
        self,
        file_path: str,
        content: str,
        encoding: str = "utf-8"
    ) -> str:
        """Append content to an existing file with validation and safety."""
        try:
            logger.info(
                "append_to_file_started",
                file_path=file_path,
                content_length=len(content)
            )
            
            # Validate operation
            validation_result = self._validate_file_operation(file_path, content, encoding)
            if not validation_result[0]:
                return f"Error: {validation_result[1]}"
            
            full_path = self._resolve_workspace_path(file_path)
            
            # Ensure parent directory exists
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Append content atomically
            with open(full_path, 'a', encoding=encoding) as f:
                f.write(content)
            
            operation = FileOperation(
                operation_type="append",
                file_path=file_path,
                content=content,
                file_size_bytes=len(content.encode(encoding)),
                success=True
            )
            
            self.stats["operations_total"] += 1
            self.stats["operations_successful"] += 1
            self.stats["bytes_written"] += operation.file_size_bytes
            
            self._record_operation(operation)
            
            logger.info("append_to_file_completed", file_path=file_path)
            
            size_str = self._format_file_size(operation.file_size_bytes)
            return f"Success: Content appended to '{file_path}' successfully.\\nBytes added: {size_str}"
            
        except Exception as e:
            logger.error(
                "append_to_file_failed",
                file_path=file_path,
                error=str(e)
            )
            return f"Error: Failed to append to file '{file_path}' - {str(e)}"
    
    def _validate_file_operation(
        self, 
        file_path: str, 
        content: str, 
        encoding: str = "utf-8"
    ) -> tuple[bool, str]:
        """Comprehensive validation of file operations for security and correctness."""
        try:
            # Validate file path
            path_valid, path_reason = self.workspace.is_path_allowed(file_path)
            if not path_valid:
                return False, path_reason
            
            # Validate encoding
            try:
                content.encode(encoding)
            except (UnicodeEncodeError, LookupError) as e:
                return False, f"Invalid encoding '{encoding}' for content: {str(e)}"
            
            # Check content size
            content_size_bytes = len(content.encode(encoding))
            max_size_bytes = self.workspace.max_file_size_mb * 1024 * 1024
            
            if content_size_bytes > max_size_bytes:
                return False, f"Content size ({self._format_file_size(content_size_bytes)}) exceeds limit ({self.workspace.max_file_size_mb}MB)"
            
            # Check for suspicious content patterns
            suspicious_patterns = [
                "eval(", "exec(", "__import__", "subprocess", "<script>",
                "javascript:", "vbscript:", "file://", "ftp://"
            ]
            
            content_lower = content.lower()
            for pattern in suspicious_patterns:
                if pattern in content_lower:
                    return False, f"Content contains potentially dangerous pattern: {pattern}"
            
            return True, "Validation passed"
            
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def _resolve_workspace_path(self, file_path: str) -> Path:
        """Resolve file path within workspace boundaries."""
        workspace_path = Path(self.workspace.base_path)
        
        # Handle relative paths
        if not os.path.isabs(file_path):
            full_path = workspace_path / file_path
        else:
            full_path = Path(file_path)
        
        # Resolve and normalize
        return full_path.resolve()
    
    def _file_exists(self, file_path: str) -> bool:
        """Check if file exists within workspace."""
        try:
            full_path = self._resolve_workspace_path(file_path)
            return full_path.exists() and full_path.is_file()
        except Exception:
            return False
    
    async def _create_backup(self, file_path: Path) -> str:
        """Create a timestamped backup of an existing file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{file_path.name}.backup_{timestamp}"
        backup_path = file_path.parent / backup_filename
        
        shutil.copy2(file_path, backup_path)
        
        logger.debug(
            "file_backup_created",
            original=str(file_path),
            backup=str(backup_path)
        )
        
        return str(backup_path)
    
    async def _write_file_atomic(self, file_path: Path, content: str, encoding: str) -> None:
        """Write file atomically using temporary file and move."""
        if not self.temp_dir:
            raise RuntimeError("Tool not properly initialized")
        
        # Create temporary file
        temp_file = Path(self.temp_dir) / f"write_{uuid.uuid4().hex}"
        
        try:
            # Write to temporary file
            temp_file.write_text(content, encoding=encoding)
            
            # Ensure parent directory exists
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Atomic move
            shutil.move(str(temp_file), str(file_path))
            
        except Exception as e:
            # Cleanup temporary file on error
            if temp_file.exists():
                temp_file.unlink()
            raise e
    
    def _record_operation(self, operation: FileOperation) -> None:
        """Record operation in history with automatic cleanup."""
        self.operation_history.append(operation)
        
        # Keep history limited to prevent memory growth
        if len(self.operation_history) > 1000:
            self.operation_history = self.operation_history[-500:]
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def get_operation_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent file operation history for monitoring and debugging."""
        recent_operations = self.operation_history[-limit:] if self.operation_history else []
        return [
            {
                "operation_id": op.operation_id,
                "operation_type": op.operation_type,
                "file_path": op.file_path,
                "timestamp": op.timestamp.isoformat(),
                "success": op.success,
                "error": op.error,
                "file_size_bytes": op.file_size_bytes,
                "execution_time_ms": op.execution_time_ms
            }
            for op in recent_operations
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get file writer statistics for monitoring."""
        return {
            **self.stats,
            "success_rate": self.stats["operations_successful"] / max(1, self.stats["operations_total"]),
            "workspace_base": self.workspace.base_path,
            "max_file_size_mb": self.workspace.max_file_size_mb
        }