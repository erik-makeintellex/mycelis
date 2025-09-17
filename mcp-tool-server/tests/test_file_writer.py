"""
Unit Tests for File Writer Tool.

This module contains comprehensive unit tests for the file writer tool
including workspace validation, security controls, atomic operations,
backup mechanisms, and error handling.

The tests cover both the tool function interfaces and the underlying
FileWriterTool class to ensure reliability and security compliance.
"""

import pytest
import asyncio
import json
import yaml
import tempfile
import shutil
import os
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

# Test imports
from tools.file_writer import (
    write_text_file,
    write_structured_data,
    append_to_file,
    FileWriterTool,
    FileOperation,
    WorkspaceConfig
)


class TestWorkspaceConfig:
    """Test the WorkspaceConfig validation and security controls."""
    
    def test_workspace_config_creation(self):
        """Test WorkspaceConfig creation with default values."""
        config = WorkspaceConfig(base_path="/tmp/test_workspace")
        
        assert config.base_path == "/tmp/test_workspace"
        assert ".txt" in config.allowed_extensions
        assert ".json" in config.allowed_extensions
        assert "password" in config.blocked_patterns
        assert config.max_file_size_mb == 10.0
        assert config.backup_enabled is True
        assert config.max_files_per_directory == 1000
    
    def test_path_validation_within_workspace(self):
        """Test path validation for files within workspace."""
        config = WorkspaceConfig(base_path="/tmp/workspace")
        
        # Valid paths within workspace
        valid_paths = [
            "/tmp/workspace/file.txt",
            "/tmp/workspace/subdir/file.json",
            "/tmp/workspace/deep/nested/path/file.md"
        ]
        
        for path in valid_paths:
            is_allowed, reason = config.is_path_allowed(path)
            assert is_allowed, f"Path {path} should be allowed: {reason}"
    
    def test_path_validation_outside_workspace(self):
        """Test path validation rejects paths outside workspace."""
        config = WorkspaceConfig(base_path="/tmp/workspace")
        
        # Invalid paths outside workspace
        invalid_paths = [
            "/etc/passwd",
            "/tmp/other_dir/file.txt",
            "/home/user/file.txt",
            "../outside.txt"
        ]
        
        for path in invalid_paths:
            is_allowed, reason = config.is_path_allowed(path)
            assert not is_allowed, f"Path {path} should be blocked"
            assert "outside workspace" in reason or "traversal" in reason
    
    def test_path_traversal_prevention(self):
        """Test prevention of path traversal attacks."""
        config = WorkspaceConfig(base_path="/tmp/workspace")
        
        # Path traversal attempts
        traversal_paths = [
            "../../../etc/passwd",
            "~/../../etc/hosts",
            "subdir/../../outside.txt",
            "file/../../../etc/shadow"
        ]
        
        for path in traversal_paths:
            is_allowed, reason = config.is_path_allowed(path)
            assert not is_allowed, f"Traversal path {path} should be blocked"
            assert "traversal" in reason.lower()
    
    def test_extension_filtering(self):
        """Test file extension filtering."""
        config = WorkspaceConfig(
            base_path="/tmp/workspace",
            allowed_extensions=[".txt", ".json"]
        )
        
        # Allowed extensions
        is_allowed, _ = config.is_path_allowed("/tmp/workspace/file.txt")
        assert is_allowed
        
        is_allowed, _ = config.is_path_allowed("/tmp/workspace/data.json")
        assert is_allowed
        
        # Blocked extensions
        is_allowed, reason = config.is_path_allowed("/tmp/workspace/script.exe")
        assert not is_allowed
        assert "not allowed" in reason
    
    def test_blocked_patterns(self):
        """Test blocked pattern filtering."""
        config = WorkspaceConfig(
            base_path="/tmp/workspace",
            blocked_patterns=["password", "secret", ".env"]
        )
        
        # Blocked patterns
        blocked_files = [
            "/tmp/workspace/password.txt",
            "/tmp/workspace/secret_keys.json",
            "/tmp/workspace/.env"
        ]
        
        for path in blocked_files:
            is_allowed, reason = config.is_path_allowed(path)
            assert not is_allowed, f"File {path} should be blocked"
            assert "blocked pattern" in reason


class TestFileOperation:
    """Test the FileOperation model."""
    
    def test_file_operation_creation(self):
        """Test FileOperation model creation and validation."""
        operation = FileOperation(
            operation_type="create",
            file_path="/tmp/test.txt",
            content="test content"
        )
        
        assert operation.operation_type == "create"
        assert operation.file_path == "/tmp/test.txt"
        assert operation.content == "test content"
        assert operation.operation_id is not None
        assert operation.timestamp is not None
        assert operation.success is False  # Default value
    
    def test_operation_type_validation(self):
        """Test operation type validation."""
        # Valid operation types
        valid_types = ["create", "update", "delete", "backup", "append"]
        
        for op_type in valid_types:
            operation = FileOperation(
                operation_type=op_type,
                file_path="/tmp/test.txt"
            )
            assert operation.operation_type == op_type
        
        # Invalid operation type
        with pytest.raises(ValueError):
            FileOperation(
                operation_type="invalid_type",
                file_path="/tmp/test.txt"
            )


class TestFileWriterTool:
    """Test the FileWriterTool class functionality."""
    
    @pytest.fixture
    async def temp_workspace(self):
        """Create a temporary workspace for testing."""
        temp_dir = tempfile.mkdtemp(prefix="test_workspace_")
        yield temp_dir
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    async def file_writer(self, temp_workspace):
        """Create a file writer instance for testing."""
        writer = FileWriterTool(workspace_base=temp_workspace)
        await writer.initialize()
        yield writer
        await writer.cleanup()
    
    @pytest.mark.asyncio
    async def test_tool_initialization(self, temp_workspace):
        """Test file writer initialization and cleanup."""
        writer = FileWriterTool(workspace_base=temp_workspace)
        
        # Test initialization
        await writer.initialize()
        
        assert Path(temp_workspace).exists()
        assert writer.temp_dir is not None
        assert Path(writer.temp_dir).exists()
        
        # Test cleanup
        temp_dir = writer.temp_dir
        await writer.cleanup()
        
        assert not Path(temp_dir).exists()
        assert writer.temp_dir is None
    
    @pytest.mark.asyncio
    async def test_write_text_file_create(self, file_writer, temp_workspace):
        """Test creating a new text file."""
        file_path = "test_file.txt"
        content = "Hello, World!\nThis is a test file."
        
        result = await file_writer.write_text_file(file_path, content)
        
        # Check success message
        assert "Success: File 'test_file.txt' has been written successfully" in result
        assert "Operation Type: Create" in result
        assert "Operation ID:" in result
        
        # Verify file was created
        full_path = Path(temp_workspace) / file_path
        assert full_path.exists()
        
        # Verify content
        written_content = full_path.read_text(encoding="utf-8")
        assert written_content == content
        
        # Check statistics
        stats = file_writer.get_stats()
        assert stats["operations_total"] == 1
        assert stats["operations_successful"] == 1
        assert stats["files_created"] == 1
        assert stats["bytes_written"] == len(content.encode("utf-8"))
    
    @pytest.mark.asyncio
    async def test_write_text_file_update_with_backup(self, file_writer, temp_workspace):
        """Test updating an existing file with backup creation."""
        file_path = "update_test.txt"
        original_content = "Original content"
        new_content = "Updated content"
        
        # Create original file
        full_path = Path(temp_workspace) / file_path
        full_path.write_text(original_content, encoding="utf-8")
        
        # Update file
        result = await file_writer.write_text_file(file_path, new_content, create_backup=True)
        
        # Check success and backup creation
        assert "Success: File 'update_test.txt' has been written successfully" in result
        assert "Operation Type: Update" in result
        assert "Backup created:" in result
        
        # Verify content updated
        written_content = full_path.read_text(encoding="utf-8")
        assert written_content == new_content
        
        # Verify backup exists
        backup_files = list(full_path.parent.glob(f"{full_path.name}.backup_*"))
        assert len(backup_files) == 1
        
        # Verify backup content
        backup_content = backup_files[0].read_text(encoding="utf-8")
        assert backup_content == original_content
        
        # Check statistics
        stats = file_writer.get_stats()
        assert stats["files_updated"] == 1
        assert stats["backups_created"] == 1
    
    @pytest.mark.asyncio
    async def test_write_structured_data_json(self, file_writer, temp_workspace):
        """Test writing structured data as JSON."""
        file_path = "data.json"
        data = {
            "name": "Test User",
            "age": 30,
            "skills": ["Python", "JavaScript", "AI"],
            "metadata": {
                "created": "2024-01-01",
                "version": 1.0
            }
        }
        
        result = await file_writer.write_structured_data(file_path, data, "json")
        
        assert "Success: File 'data.json' has been written successfully" in result
        
        # Verify file content
        full_path = Path(temp_workspace) / file_path
        written_data = json.loads(full_path.read_text(encoding="utf-8"))
        assert written_data == data
    
    @pytest.mark.asyncio
    async def test_write_structured_data_yaml(self, file_writer, temp_workspace):
        """Test writing structured data as YAML."""
        file_path = "config.yaml"
        data = {
            "database": {
                "host": "localhost",
                "port": 5432,
                "name": "testdb"
            },
            "features": ["auth", "api", "dashboard"]
        }
        
        result = await file_writer.write_structured_data(file_path, data, "yaml")
        
        assert "Success: File 'config.yaml' has been written successfully" in result
        
        # Verify file content
        full_path = Path(temp_workspace) / file_path
        written_data = yaml.safe_load(full_path.read_text(encoding="utf-8"))
        assert written_data == data
    
    @pytest.mark.asyncio
    async def test_append_to_file(self, file_writer, temp_workspace):
        """Test appending content to a file."""
        file_path = "append_test.txt"
        initial_content = "Line 1\nLine 2\n"
        append_content = "Line 3\nLine 4\n"
        
        # Create initial file
        full_path = Path(temp_workspace) / file_path
        full_path.write_text(initial_content, encoding="utf-8")
        
        # Append content
        result = await file_writer.append_to_file(file_path, append_content)
        
        assert "Success: Content appended to 'append_test.txt' successfully" in result
        
        # Verify final content
        final_content = full_path.read_text(encoding="utf-8")
        assert final_content == initial_content + append_content
    
    @pytest.mark.asyncio
    async def test_file_size_validation(self, file_writer):
        """Test file size limit validation."""
        # Set small file size limit for testing
        file_writer.workspace.max_file_size_mb = 0.001  # 1KB limit
        
        large_content = "x" * 2048  # 2KB content
        
        result = await file_writer.write_text_file("large_file.txt", large_content)
        
        assert "Error:" in result
        assert "exceeds limit" in result
    
    @pytest.mark.asyncio
    async def test_path_validation_errors(self, file_writer):
        """Test various path validation errors."""
        # Path outside workspace
        result = await file_writer.write_text_file("../../outside.txt", "content")
        assert "Error:" in result
        assert "traversal" in result
        
        # Blocked pattern
        result = await file_writer.write_text_file("password.txt", "content")
        assert "Error:" in result
        assert "blocked pattern" in result
    
    @pytest.mark.asyncio
    async def test_encoding_validation(self, file_writer):
        """Test encoding validation and error handling."""
        # Valid encoding
        result = await file_writer.write_text_file("utf8_test.txt", "Hello 世界", "utf-8")
        assert "Success:" in result
        
        # Invalid encoding
        result = await file_writer.write_text_file("invalid_encoding.txt", "test", "invalid-encoding")
        assert "Error:" in result
        assert "Invalid encoding" in result
    
    @pytest.mark.asyncio
    async def test_suspicious_content_detection(self, file_writer):
        """Test detection of suspicious content patterns."""
        suspicious_contents = [
            "eval(malicious_code)",
            "<script>alert('xss')</script>",
            "subprocess.call(['rm', '-rf', '/'])",
            "javascript:alert('xss')"
        ]
        
        for content in suspicious_contents:
            result = await file_writer.write_text_file("suspicious.txt", content)
            assert "Error:" in result
            assert "dangerous pattern" in result
    
    @pytest.mark.asyncio
    async def test_operation_history_tracking(self, file_writer):
        """Test operation history tracking."""
        # Perform several operations
        await file_writer.write_text_file("file1.txt", "content1")
        await file_writer.write_text_file("file2.txt", "content2")
        await file_writer.append_to_file("file1.txt", " appended")
        
        # Check history
        history = file_writer.get_operation_history()
        assert len(history) == 3
        
        # Verify operation details
        operations = [op["operation_type"] for op in history]
        assert "create" in operations
        assert "append" in operations
        
        # Check that all operations have required fields
        for op in history:
            assert "operation_id" in op
            assert "timestamp" in op
            assert "success" in op
            assert "file_size_bytes" in op
    
    @pytest.mark.asyncio
    async def test_atomic_write_operations(self, file_writer, temp_workspace):
        """Test that write operations are atomic."""
        file_path = "atomic_test.txt"
        content = "Test atomic write"
        
        # Mock a failure during write to test atomicity
        original_move = shutil.move
        
        def failing_move(*args, **kwargs):
            raise OSError("Simulated failure")
        
        with patch('shutil.move', side_effect=failing_move):
            result = await file_writer.write_text_file(file_path, content)
            
            # Operation should fail
            assert "Error:" in result
            
            # File should not exist (atomic failure)
            full_path = Path(temp_workspace) / file_path
            assert not full_path.exists()
    
    @pytest.mark.asyncio
    async def test_concurrent_operations(self, file_writer):
        """Test handling of concurrent file operations."""
        # Create multiple concurrent write operations
        tasks = []
        for i in range(5):
            task = file_writer.write_text_file(f"concurrent_{i}.txt", f"Content {i}")
            tasks.append(task)
        
        # Wait for all operations to complete
        results = await asyncio.gather(*tasks)
        
        # All operations should succeed
        for result in results:
            assert "Success:" in result
        
        # Check statistics
        stats = file_writer.get_stats()
        assert stats["operations_successful"] == 5
        assert stats["files_created"] == 5


class TestFileWriterFunctions:
    """Test the main file writer function interfaces."""
    
    @pytest.mark.asyncio
    @patch('tools.file_writer.FileWriterTool')
    async def test_write_text_file_function(self, mock_tool_class):
        """Test write_text_file function interface."""
        # Mock the tool instance
        mock_tool = AsyncMock()
        mock_tool.write_text_file.return_value = "Success: File written"
        mock_tool_class.return_value = mock_tool
        
        result = await write_text_file("test.txt", "content", "utf-8", True)
        
        # Verify tool was created and used correctly
        mock_tool_class.assert_called_once()
        mock_tool.initialize.assert_called_once()
        mock_tool.write_text_file.assert_called_once_with(
            file_path="test.txt",
            content="content",
            encoding="utf-8",
            create_backup=True
        )
        mock_tool.cleanup.assert_called_once()
        
        assert result == "Success: File written"
    
    @pytest.mark.asyncio
    @patch('tools.file_writer.FileWriterTool')
    async def test_write_structured_data_function(self, mock_tool_class):
        """Test write_structured_data function interface."""
        mock_tool = AsyncMock()
        mock_tool.write_structured_data.return_value = "Success: Data written"
        mock_tool_class.return_value = mock_tool
        
        test_data = {"key": "value"}
        result = await write_structured_data("data.json", test_data, "json", True)
        
        mock_tool.write_structured_data.assert_called_once_with(
            file_path="data.json",
            data=test_data,
            format_type="json",
            create_backup=True
        )
        
        assert result == "Success: Data written"
    
    @pytest.mark.asyncio
    @patch('tools.file_writer.FileWriterTool')
    async def test_append_to_file_function(self, mock_tool_class):
        """Test append_to_file function interface."""
        mock_tool = AsyncMock()
        mock_tool.append_to_file.return_value = "Success: Content appended"
        mock_tool_class.return_value = mock_tool
        
        result = await append_to_file("log.txt", "new entry", "utf-8")
        
        mock_tool.append_to_file.assert_called_once_with(
            file_path="log.txt",
            content="new entry",
            encoding="utf-8"
        )
        
        assert result == "Success: Content appended"
    
    @pytest.mark.asyncio
    @patch('tools.file_writer.FileWriterTool')
    async def test_function_error_handling(self, mock_tool_class):
        """Test error handling in function interfaces."""
        # Test ValueError handling
        mock_tool = AsyncMock()
        mock_tool.write_text_file.side_effect = ValueError("Invalid path")
        mock_tool_class.return_value = mock_tool
        
        result = await write_text_file("invalid", "content")
        
        assert "File Write Error: Invalid parameters" in result
        assert "Invalid path" in result
        mock_tool.cleanup.assert_called_once()
        
        # Test OSError handling
        mock_tool.reset_mock()
        mock_tool.write_text_file.side_effect = OSError("Permission denied")
        
        result = await write_text_file("test.txt", "content")
        
        assert "File Write Error: System error" in result
        assert "Permission denied" in result
        
        # Test unexpected error handling
        mock_tool.reset_mock()
        mock_tool.write_text_file.side_effect = RuntimeError("Unexpected error")
        
        result = await write_text_file("test.txt", "content")
        
        assert "File Write Error: Unexpected error" in result


class TestFileWriterIntegration:
    """Integration tests for file writer functionality."""
    
    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_end_to_end_file_operations(self):
        """Test complete file operation workflow."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create file writer
            writer = FileWriterTool(workspace_base=temp_dir)
            await writer.initialize()
            
            try:
                # Test file creation
                result = await writer.write_text_file("test.txt", "Initial content")
                assert "Success:" in result
                
                # Test file update with backup
                result = await writer.write_text_file("test.txt", "Updated content", create_backup=True)
                assert "Success:" in result
                assert "Backup created:" in result
                
                # Test append operation
                result = await writer.append_to_file("test.txt", "\nAppended line")
                assert "Success:" in result
                
                # Test structured data writing
                data = {"test": True, "value": 42}
                result = await writer.write_structured_data("data.json", data)
                assert "Success:" in result
                
                # Verify final state
                test_file = Path(temp_dir) / "test.txt"
                content = test_file.read_text()
                assert "Updated content\nAppended line" == content
                
                data_file = Path(temp_dir) / "data.json"
                loaded_data = json.loads(data_file.read_text())
                assert loaded_data == data
                
                # Check statistics
                stats = writer.get_stats()
                assert stats["operations_successful"] >= 4
                assert stats["files_created"] >= 2
                
            finally:
                await writer.cleanup()
    
    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_file_writer_performance(self):
        """Test file writer performance characteristics."""
        with tempfile.TemporaryDirectory() as temp_dir:
            writer = FileWriterTool(workspace_base=temp_dir)
            await writer.initialize()
            
            try:
                import time
                
                # Test single large file performance
                large_content = "x" * (1024 * 1024)  # 1MB content
                start_time = time.time()
                
                result = await writer.write_text_file("large.txt", large_content)
                
                end_time = time.time()
                execution_time = end_time - start_time
                
                assert "Success:" in result
                assert execution_time < 5.0  # Should complete within 5 seconds
                
                # Test multiple small files performance
                start_time = time.time()
                
                tasks = []
                for i in range(10):
                    task = writer.write_text_file(f"small_{i}.txt", f"Content {i}")
                    tasks.append(task)
                
                results = await asyncio.gather(*tasks)
                
                end_time = time.time()
                batch_time = end_time - start_time
                
                # All should succeed
                for result in results:
                    assert "Success:" in result
                
                assert batch_time < 2.0  # Batch should complete quickly
                
            finally:
                await writer.cleanup()


# Test utilities and fixtures
@pytest.fixture
def sample_structured_data():
    """Provide sample structured data for testing."""
    return {
        "user": {
            "name": "Test User",
            "email": "test@example.com",
            "preferences": {
                "theme": "dark",
                "notifications": True
            }
        },
        "data": [1, 2, 3, 4, 5],
        "metadata": {
            "version": "1.0",
            "created": "2024-01-01T00:00:00Z"
        }
    }


@pytest.fixture
def sample_text_content():
    """Provide sample text content for testing."""
    return """# Test Document

This is a sample document for testing file writer functionality.

## Features
- Text writing
- Backup creation
- Atomic operations
- Security validation

## Content
Lorem ipsum dolor sit amet, consectetur adipiscing elit.
Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.
"""


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )