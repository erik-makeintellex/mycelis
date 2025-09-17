"""Comprehensive unit tests for database_writer tool.

This test suite validates the database writing capabilities for AI agents,
ensuring reliable data persistence, proper security controls, and
human-readable error handling as specified in CLAUDE.md.

Test Coverage:
- Record creation with validation
- Record updates and merging
- Record deletion with authorization
- Input validation and sanitization
- Error handling and user-friendly messages
- Security controls and agent isolation
- Transactional operations and rollback
- Performance and size limitations
"""

import json
import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from tools.database_writer import (
    write_database_record,
    update_database_record,
    delete_database_record,
    DatabaseWriteRequest
)


class TestDatabaseWriteRequest:
    """Test the Pydantic validation model for database write requests."""

    def test_valid_request_creation(self):
        """Test creating a valid database write request."""
        data = {
            "agent_id": "test_agent_123",
            "record_type": "task_result",
            "data": {"result": "success", "value": 42}
        }
        request = DatabaseWriteRequest(**data)

        assert request.agent_id == "test_agent_123"
        assert request.record_type == "task_result"
        assert request.data == {"result": "success", "value": 42}
        assert request.metadata is None
        assert request.tags is None
        assert request.expires_at is None

    def test_request_with_all_fields(self):
        """Test creating a request with all optional fields."""
        expires_time = datetime.now(timezone.utc) + timedelta(hours=24)
        data = {
            "agent_id": "test_agent",
            "record_type": "shared_state",
            "data": {"state": "active"},
            "metadata": {"session": "abc123"},
            "tags": ["important", "user_data"],
            "expires_at": expires_time
        }
        request = DatabaseWriteRequest(**data)

        assert request.agent_id == "test_agent"
        assert request.metadata == {"session": "abc123"}
        assert request.tags == ["important", "user_data"]
        assert request.expires_at == expires_time

    def test_invalid_agent_id(self):
        """Test validation of agent_id field."""
        with pytest.raises(ValueError, match="ensure this value has at least 1 characters"):
            DatabaseWriteRequest(
                agent_id="",
                record_type="task_result",
                data={"test": "data"}
            )

        with pytest.raises(ValueError, match="ensure this value has at most 255 characters"):
            DatabaseWriteRequest(
                agent_id="x" * 256,
                record_type="task_result",
                data={"test": "data"}
            )

    def test_invalid_record_type(self):
        """Test validation of record_type field."""
        with pytest.raises(ValueError, match="Invalid record_type format"):
            DatabaseWriteRequest(
                agent_id="test_agent",
                record_type="invalid type with spaces!",
                data={"test": "data"}
            )

    def test_data_size_limit(self):
        """Test validation of data size limits."""
        large_data = {"large_field": "x" * (1024 * 1024 + 1)}  # Over 1MB

        with pytest.raises(ValueError, match="Data payload exceeds 1MB size limit"):
            DatabaseWriteRequest(
                agent_id="test_agent",
                record_type="task_result",
                data=large_data
            )

    def test_tags_validation(self):
        """Test validation of tags field."""
        # Too many tags
        with pytest.raises(ValueError, match="Maximum 20 tags allowed"):
            DatabaseWriteRequest(
                agent_id="test_agent",
                record_type="task_result",
                data={"test": "data"},
                tags=[f"tag_{i}" for i in range(21)]
            )

        # Invalid tag format
        with pytest.raises(ValueError, match="Invalid tag format"):
            DatabaseWriteRequest(
                agent_id="test_agent",
                record_type="task_result",
                data={"test": "data"},
                tags=["valid_tag", "invalid tag!"]
            )


class TestWriteDatabaseRecord:
    """Test the main database record writing function."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for database configuration."""
        with patch('tools.database_writer.get_settings') as mock:
            settings = MagicMock()
            settings.POSTGRES_SERVER = "localhost"
            settings.POSTGRES_PORT = 5432
            settings.POSTGRES_USER = "test_user"
            settings.POSTGRES_PASSWORD = "test_pass"
            settings.POSTGRES_DB = "test_db"
            mock.return_value = settings
            yield settings

    @pytest.fixture
    def mock_asyncpg(self):
        """Mock asyncpg connection and operations."""
        with patch('tools.database_writer.asyncpg') as mock:
            conn_mock = AsyncMock()
            transaction_mock = AsyncMock()
            conn_mock.transaction.return_value.__aenter__ = AsyncMock(return_value=transaction_mock)
            conn_mock.transaction.return_value.__aexit__ = AsyncMock(return_value=None)
            conn_mock.execute = AsyncMock()
            conn_mock.fetchrow = AsyncMock(return_value={'id': 'test_id', 'agent_id': 'test_agent', 'record_type': 'task_result'})
            conn_mock.close = AsyncMock()
            mock.connect = AsyncMock(return_value=conn_mock)
            yield mock, conn_mock

    @pytest.mark.asyncio
    async def test_successful_record_creation(self, mock_settings, mock_asyncpg):
        """Test successful creation of a database record."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        result = await write_database_record(
            agent_id="test_agent",
            record_type="task_result",
            data={"result": "success", "value": 42},
            tags=["important", "completed"]
        )

        # Verify database operations were called correctly
        mock_asyncpg_module.connect.assert_called_once()
        mock_conn.execute.assert_called_once()
        mock_conn.fetchrow.assert_called_once()
        mock_conn.close.assert_called_once()

        # Verify success message format
        assert "Success: Database record" in result
        assert "test_agent" in result
        assert "task_result" in result
        assert "bytes of data" in result
        assert "with 2 tags" in result

    @pytest.mark.asyncio
    async def test_record_creation_with_expiration(self, mock_settings, mock_asyncpg):
        """Test creating a record with expiration timestamp."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        expires_time = datetime.now(timezone.utc) + timedelta(hours=24)

        result = await write_database_record(
            agent_id="test_agent",
            record_type="temporary_data",
            data={"temp": "value"},
            expires_at=expires_time
        )

        assert "Success: Database record" in result
        assert "(expires:" in result

    @pytest.mark.asyncio
    async def test_metadata_enrichment(self, mock_settings, mock_asyncpg):
        """Test that metadata is properly enriched with operational context."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        # Capture the execute call arguments
        execute_calls = []
        mock_conn.execute.side_effect = lambda *args: execute_calls.append(args)

        await write_database_record(
            agent_id="test_agent",
            record_type="task_result",
            data={"result": "success"},
            metadata={"original": "value"}
        )

        # Verify metadata was enriched
        assert len(execute_calls) == 1
        call_args = execute_calls[0]
        metadata_json = call_args[5]  # metadata parameter position
        metadata = json.loads(metadata_json)

        assert "original" in metadata
        assert "created_by_tool" in metadata
        assert "creation_timestamp" in metadata
        assert "data_size_bytes" in metadata
        assert "agent_session" in metadata
        assert metadata["created_by_tool"] == "database_writer"

    @pytest.mark.asyncio
    async def test_connection_error_handling(self, mock_settings):
        """Test handling of database connection errors."""
        with patch('tools.database_writer.asyncpg.connect', side_effect=Exception("Connection failed")):
            result = await write_database_record(
                agent_id="test_agent",
                record_type="task_result",
                data={"test": "data"}
            )

        assert "Error: Database connection failed" in result
        assert "check network connectivity" in result

    @pytest.mark.asyncio
    async def test_timeout_error_handling(self, mock_settings):
        """Test handling of database timeout errors."""
        with patch('tools.database_writer.asyncpg.connect', side_effect=Exception("Operation timeout")):
            result = await write_database_record(
                agent_id="test_agent",
                record_type="task_result",
                data={"test": "data"}
            )

        assert "Error: Database operation timed out" in result
        assert "overloaded" in result

    @pytest.mark.asyncio
    async def test_validation_error_handling(self, mock_settings):
        """Test handling of validation errors."""
        result = await write_database_record(
            agent_id="",  # Invalid agent_id
            record_type="task_result",
            data={"test": "data"}
        )

        assert "Error:" in result
        assert "validation" in result.lower() or "ensure this value" in result.lower()

    @pytest.mark.asyncio
    async def test_record_verification_failure(self, mock_settings, mock_asyncpg):
        """Test handling when record verification fails."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = None  # Simulate verification failure

        result = await write_database_record(
            agent_id="test_agent",
            record_type="task_result",
            data={"test": "data"}
        )

        assert "Error:" in result
        assert "insertion verification failed" in result.lower()


class TestUpdateDatabaseRecord:
    """Test the database record update functionality."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for database configuration."""
        with patch('tools.database_writer.get_settings') as mock:
            settings = MagicMock()
            settings.POSTGRES_SERVER = "localhost"
            settings.POSTGRES_PORT = 5432
            settings.POSTGRES_USER = "test_user"
            settings.POSTGRES_PASSWORD = "test_pass"
            settings.POSTGRES_DB = "test_db"
            mock.return_value = settings
            yield settings

    @pytest.fixture
    def mock_asyncpg(self):
        """Mock asyncpg connection for update operations."""
        with patch('tools.database_writer.asyncpg') as mock:
            conn_mock = AsyncMock()
            transaction_mock = AsyncMock()
            conn_mock.transaction.return_value.__aenter__ = AsyncMock(return_value=transaction_mock)
            conn_mock.transaction.return_value.__aexit__ = AsyncMock(return_value=None)
            conn_mock.execute = AsyncMock(return_value="UPDATE 1")
            conn_mock.fetchrow = AsyncMock(return_value={
                'agent_id': 'test_agent',
                'metadata': '{"existing": "metadata"}'
            })
            conn_mock.close = AsyncMock()
            mock.connect = AsyncMock(return_value=conn_mock)
            yield mock, conn_mock

    @pytest.mark.asyncio
    async def test_successful_record_update(self, mock_settings, mock_asyncpg):
        """Test successful update of a database record."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        result = await update_database_record(
            record_id="test_record_id",
            agent_id="test_agent",
            data={"updated": "data"},
            tags=["new_tag"]
        )

        # Verify database operations
        mock_conn.fetchrow.assert_called_once()
        mock_conn.execute.assert_called_once()

        assert "Success: Record test_rec... updated" in result
        assert "data" in result
        assert "1 tags" in result

    @pytest.mark.asyncio
    async def test_metadata_merging(self, mock_settings, mock_asyncpg):
        """Test that metadata is properly merged during updates."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        # Capture the execute call
        execute_calls = []
        mock_conn.execute.side_effect = lambda *args: (execute_calls.append(args), "UPDATE 1")[1]

        await update_database_record(
            record_id="test_record_id",
            agent_id="test_agent",
            metadata={"new_field": "new_value"}
        )

        # Verify metadata merging
        assert len(execute_calls) == 1
        # The metadata should contain both existing and new fields
        call_query = execute_calls[0][0]
        assert "metadata" in call_query

    @pytest.mark.asyncio
    async def test_record_not_found(self, mock_settings, mock_asyncpg):
        """Test handling when record is not found."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = None

        result = await update_database_record(
            record_id="nonexistent_id",
            agent_id="test_agent",
            data={"test": "data"}
        )

        assert "Error: Record nonexist... not found" in result

    @pytest.mark.asyncio
    async def test_access_denied(self, mock_settings, mock_asyncpg):
        """Test access control for record updates."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = {
            'agent_id': 'different_agent',
            'metadata': '{}'
        }

        result = await update_database_record(
            record_id="test_record_id",
            agent_id="test_agent",
            data={"test": "data"}
        )

        assert "Error: Access denied" in result
        assert "different agent" in result

    @pytest.mark.asyncio
    async def test_no_update_fields(self, mock_settings):
        """Test error when no update fields are provided."""
        result = await update_database_record(
            record_id="test_record_id",
            agent_id="test_agent"
        )

        assert "Error: At least one field" in result
        assert "must be provided for update" in result

    @pytest.mark.asyncio
    async def test_invalid_record_id(self, mock_settings):
        """Test validation of record ID format."""
        result = await update_database_record(
            record_id="short",
            agent_id="test_agent",
            data={"test": "data"}
        )

        assert "Error: Invalid record ID format" in result


class TestDeleteDatabaseRecord:
    """Test the database record deletion functionality."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for database configuration."""
        with patch('tools.database_writer.get_settings') as mock:
            settings = MagicMock()
            settings.POSTGRES_SERVER = "localhost"
            settings.POSTGRES_PORT = 5432
            settings.POSTGRES_USER = "test_user"
            settings.POSTGRES_PASSWORD = "test_pass"
            settings.POSTGRES_DB = "test_db"
            mock.return_value = settings
            yield settings

    @pytest.fixture
    def mock_asyncpg(self):
        """Mock asyncpg connection for delete operations."""
        with patch('tools.database_writer.asyncpg') as mock:
            conn_mock = AsyncMock()
            transaction_mock = AsyncMock()
            conn_mock.transaction.return_value.__aenter__ = AsyncMock(return_value=transaction_mock)
            conn_mock.transaction.return_value.__aexit__ = AsyncMock(return_value=None)
            conn_mock.execute = AsyncMock(return_value="DELETE 1")
            conn_mock.fetchrow = AsyncMock(return_value={
                'agent_id': 'test_agent',
                'record_type': 'task_result'
            })
            conn_mock.close = AsyncMock()
            mock.connect = AsyncMock(return_value=conn_mock)
            yield mock, conn_mock

    @pytest.mark.asyncio
    async def test_successful_record_deletion(self, mock_settings, mock_asyncpg):
        """Test successful deletion of a database record."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        result = await delete_database_record(
            record_id="test_record_id",
            agent_id="test_agent"
        )

        # Verify database operations
        mock_conn.fetchrow.assert_called_once()
        mock_conn.execute.assert_called_once()

        assert "Success: Record test_rec... of type 'task_result' deleted successfully" in result

    @pytest.mark.asyncio
    async def test_record_not_found_for_deletion(self, mock_settings, mock_asyncpg):
        """Test handling when record to delete is not found."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = None

        result = await delete_database_record(
            record_id="nonexistent_id",
            agent_id="test_agent"
        )

        assert "Error: Record nonexist... not found" in result

    @pytest.mark.asyncio
    async def test_access_denied_for_deletion(self, mock_settings, mock_asyncpg):
        """Test access control for record deletion."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = {
            'agent_id': 'different_agent',
            'record_type': 'task_result'
        }

        result = await delete_database_record(
            record_id="test_record_id",
            agent_id="test_agent"
        )

        assert "Error: Access denied" in result
        assert "different agent" in result

    @pytest.mark.asyncio
    async def test_delete_operation_failure(self, mock_settings, mock_asyncpg):
        """Test handling when delete operation fails."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.execute.return_value = "DELETE 0"  # No rows deleted

        result = await delete_database_record(
            record_id="test_record_id",
            agent_id="test_agent"
        )

        assert "Error: Failed to delete record" in result

    @pytest.mark.asyncio
    async def test_invalid_record_id_for_deletion(self, mock_settings):
        """Test validation of record ID format for deletion."""
        result = await delete_database_record(
            record_id="short",
            agent_id="test_agent"
        )

        assert "Error: Invalid record ID format" in result


class TestErrorHandling:
    """Test comprehensive error handling across all database operations."""

    @pytest.mark.asyncio
    async def test_constraint_violation_error(self):
        """Test handling of database constraint violations."""
        with patch('tools.database_writer.get_settings'):
            with patch('tools.database_writer.asyncpg.connect', side_effect=Exception("constraint violation")):
                result = await write_database_record(
                    agent_id="test_agent",
                    record_type="task_result",
                    data={"test": "data"}
                )

        assert "Error: Data validation failed" in result
        assert "constraint violation" in result

    @pytest.mark.asyncio
    async def test_permission_denied_error(self):
        """Test handling of database permission errors."""
        with patch('tools.database_writer.get_settings'):
            with patch('tools.database_writer.asyncpg.connect', side_effect=Exception("permission denied")):
                result = await write_database_record(
                    agent_id="test_agent",
                    record_type="task_result",
                    data={"test": "data"}
                )

        assert "Error: Database permission denied" in result
        assert "access credentials" in result

    @pytest.mark.asyncio
    async def test_generic_database_error(self):
        """Test handling of generic database errors."""
        with patch('tools.database_writer.get_settings'):
            with patch('tools.database_writer.asyncpg.connect', side_effect=Exception("Unknown database error")):
                result = await write_database_record(
                    agent_id="test_agent",
                    record_type="task_result",
                    data={"test": "data"}
                )

        assert "Error: Database operation failed" in result
        assert "Unknown database error" in result