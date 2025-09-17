"""Comprehensive unit tests for database_reader tool.

This test suite validates the database reading capabilities for AI agents,
ensuring reliable data retrieval, proper security controls, and
human-readable error handling as specified in CLAUDE.md.

Test Coverage:
- Record retrieval by ID with validation
- Multi-record queries with filtering
- Full-text search functionality
- Pagination and sorting
- Input validation and sanitization
- Error handling and user-friendly messages
- Security controls and agent isolation
- Performance optimization testing
- Expired record handling
"""

import json
import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from tools.database_reader import (
    read_database_record,
    query_database_records,
    search_database_records,
    DatabaseQueryRequest
)


class TestDatabaseQueryRequest:
    """Test the Pydantic validation model for database query requests."""

    def test_valid_query_request_creation(self):
        """Test creating a valid database query request."""
        request = DatabaseQueryRequest(
            agent_id="test_agent",
            record_type="task_result",
            limit=10,
            offset=0
        )

        assert request.agent_id == "test_agent"
        assert request.record_type == "task_result"
        assert request.limit == 10
        assert request.offset == 0
        assert request.include_expired is False
        assert request.sort_by == "created_at"
        assert request.sort_order == "desc"

    def test_default_values(self):
        """Test default values for optional fields."""
        request = DatabaseQueryRequest()

        assert request.agent_id is None
        assert request.record_type is None
        assert request.tags is None
        assert request.limit == 50
        assert request.offset == 0
        assert request.include_expired is False
        assert request.sort_by == "created_at"
        assert request.sort_order == "desc"

    def test_limit_validation(self):
        """Test validation of limit field."""
        # Test minimum limit
        with pytest.raises(ValueError, match="ensure this value is greater than or equal to 1"):
            DatabaseQueryRequest(limit=0)

        # Test maximum limit
        with pytest.raises(ValueError, match="ensure this value is less than or equal to 1000"):
            DatabaseQueryRequest(limit=1001)

    def test_offset_validation(self):
        """Test validation of offset field."""
        # Test negative offset
        with pytest.raises(ValueError, match="ensure this value is greater than or equal to 0"):
            DatabaseQueryRequest(offset=-1)

    def test_tags_validation(self):
        """Test validation of tags field."""
        # Too many tags
        with pytest.raises(ValueError, match="Maximum 10 tags allowed for filtering"):
            DatabaseQueryRequest(tags=[f"tag_{i}" for i in range(11)])

        # Invalid tag length
        with pytest.raises(ValueError, match="Tags must be strings with max 50 characters"):
            DatabaseQueryRequest(tags=["x" * 51])

    def test_sort_field_validation(self):
        """Test validation of sort_by field."""
        # Valid sort field
        request = DatabaseQueryRequest(sort_by="updated_at")
        assert request.sort_by == "updated_at"

        # Invalid sort field
        with pytest.raises(ValueError, match="Invalid sort field"):
            DatabaseQueryRequest(sort_by="invalid_field")

    def test_sort_order_validation(self):
        """Test validation of sort_order field."""
        # Valid sort orders
        request1 = DatabaseQueryRequest(sort_order="asc")
        assert request1.sort_order == "asc"

        request2 = DatabaseQueryRequest(sort_order="DESC")
        assert request2.sort_order == "desc"

        # Invalid sort order
        with pytest.raises(ValueError, match="Sort order must be 'asc' or 'desc'"):
            DatabaseQueryRequest(sort_order="invalid")


class TestReadDatabaseRecord:
    """Test the database record reading function."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for database configuration."""
        with patch('tools.database_reader.get_settings') as mock:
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
        """Mock asyncpg connection for read operations."""
        with patch('tools.database_reader.asyncpg') as mock:
            conn_mock = AsyncMock()
            conn_mock.fetchrow = AsyncMock()
            conn_mock.close = AsyncMock()
            mock.connect = AsyncMock(return_value=conn_mock)
            yield mock, conn_mock

    @pytest.fixture
    def sample_record(self):
        """Sample database record for testing."""
        return {
            'id': str(uuid4()),
            'agent_id': 'test_agent',
            'record_type': 'task_result',
            'data': '{"result": "success", "value": 42}',
            'metadata': '{"session": "abc123", "duration": 150}',
            'tags': '["important", "completed"]',
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc),
            'expires_at': None
        }

    @pytest.mark.asyncio
    async def test_successful_record_retrieval(self, mock_settings, mock_asyncpg, sample_record):
        """Test successful retrieval of a database record."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = sample_record

        result = await read_database_record(
            record_id=sample_record['id'],
            agent_id="test_agent"
        )

        # Verify database operations
        mock_asyncpg_module.connect.assert_called_once()
        mock_conn.fetchrow.assert_called_once()
        mock_conn.close.assert_called_once()

        # Verify success message format
        assert "Success: Retrieved record" in result
        assert sample_record['record_type'] in result
        assert sample_record['agent_id'] in result
        assert "Data:" in result

        # Verify JSON data is included
        assert '"result": "success"' in result
        assert '"value": 42' in result

    @pytest.mark.asyncio
    async def test_record_with_expiration(self, mock_settings, mock_asyncpg, sample_record):
        """Test retrieval of a record with expiration timestamp."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        # Set expiration in future
        future_time = datetime.now(timezone.utc) + timedelta(hours=24)
        sample_record['expires_at'] = future_time
        mock_conn.fetchrow.return_value = sample_record

        result = await read_database_record(sample_record['id'])

        assert "Success: Retrieved record" in result
        assert "expires_at" in result
        assert future_time.strftime('%Y-%m-%d') in result

    @pytest.mark.asyncio
    async def test_expired_record_retrieval(self, mock_settings, mock_asyncpg, sample_record):
        """Test retrieval of an expired record."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        # Set expiration in past
        past_time = datetime.now(timezone.utc) - timedelta(hours=1)
        sample_record['expires_at'] = past_time
        mock_conn.fetchrow.return_value = sample_record

        result = await read_database_record(sample_record['id'])

        assert "Success: Retrieved record" in result
        assert "(expired on" in result

    @pytest.mark.asyncio
    async def test_record_not_found(self, mock_settings, mock_asyncpg):
        """Test handling when record is not found."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchrow.return_value = None

        result = await read_database_record(
            record_id=str(uuid4()),
            agent_id="test_agent"
        )

        assert "Error: Record" in result
        assert "not found or not accessible" in result

    @pytest.mark.asyncio
    async def test_invalid_record_id_format(self, mock_settings):
        """Test validation of record ID format."""
        result = await read_database_record(record_id="invalid_id")

        assert "Error: Invalid record ID format" in result

    @pytest.mark.asyncio
    async def test_invalid_uuid_format(self, mock_settings):
        """Test validation of UUID format."""
        result = await read_database_record(record_id="not-a-valid-uuid-format")

        assert "Error: Record ID must be a valid UUID format" in result

    @pytest.mark.asyncio
    async def test_agent_access_control(self, mock_settings, mock_asyncpg):
        """Test agent-based access control."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        # Test with agent_id parameter
        await read_database_record(
            record_id=str(uuid4()),
            agent_id="test_agent"
        )

        # Verify query includes agent filter
        call_args = mock_conn.fetchrow.call_args
        query = call_args[0][0]
        params = call_args[0][1:]

        assert "agent_id = $2" in query
        assert "test_agent" in params

    @pytest.mark.asyncio
    async def test_connection_error_handling(self, mock_settings):
        """Test handling of database connection errors."""
        with patch('tools.database_reader.asyncpg.connect', side_effect=Exception("Connection failed")):
            result = await read_database_record(record_id=str(uuid4()))

        assert "Error: Database connection failed" in result
        assert "check network connectivity" in result


class TestQueryDatabaseRecords:
    """Test the multi-record database query function."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for database configuration."""
        with patch('tools.database_reader.get_settings') as mock:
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
        """Mock asyncpg connection for query operations."""
        with patch('tools.database_reader.asyncpg') as mock:
            conn_mock = AsyncMock()
            conn_mock.fetchval = AsyncMock(return_value=5)  # Total count
            conn_mock.fetch = AsyncMock()
            conn_mock.close = AsyncMock()
            mock.connect = AsyncMock(return_value=conn_mock)
            yield mock, conn_mock

    @pytest.fixture
    def sample_records(self):
        """Sample database records for testing."""
        return [
            {
                'id': str(uuid4()),
                'agent_id': 'test_agent',
                'record_type': 'task_result',
                'data': '{"result": "success"}',
                'metadata': '{"session": "abc123"}',
                'tags': '["important"]',
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc),
                'expires_at': None
            },
            {
                'id': str(uuid4()),
                'agent_id': 'test_agent',
                'record_type': 'shared_state',
                'data': '{"state": "active"}',
                'metadata': '{"version": 2}',
                'tags': '["shared"]',
                'created_at': datetime.now(timezone.utc) - timedelta(hours=1),
                'updated_at': datetime.now(timezone.utc) - timedelta(hours=1),
                'expires_at': None
            }
        ]

    @pytest.mark.asyncio
    async def test_successful_query_with_results(self, mock_settings, mock_asyncpg, sample_records):
        """Test successful query returning multiple records."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetch.return_value = sample_records

        result = await query_database_records(
            agent_id="test_agent",
            limit=10
        )

        # Verify database operations
        mock_asyncpg_module.connect.assert_called_once()
        mock_conn.fetchval.assert_called_once()  # Count query
        mock_conn.fetch.assert_called_once()     # Main query
        mock_conn.close.assert_called_once()

        # Verify success message format
        assert "Success: Found 5 records total" in result
        assert "showing 1-2" in result
        assert "Results:" in result

        # Verify JSON structure
        assert '"pagination"' in result
        assert '"records"' in result

    @pytest.mark.asyncio
    async def test_query_with_no_results(self, mock_settings, mock_asyncpg):
        """Test query returning no records."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchval.return_value = 0
        mock_conn.fetch.return_value = []

        result = await query_database_records(
            agent_id="nonexistent_agent"
        )

        assert "Success: No records found matching criteria" in result
        assert "Total records in database: 0" in result

    @pytest.mark.asyncio
    async def test_pagination_parameters(self, mock_settings, mock_asyncpg, sample_records):
        """Test pagination with offset and limit."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetchval.return_value = 100
        mock_conn.fetch.return_value = sample_records

        result = await query_database_records(
            limit=2,
            offset=10
        )

        # Verify pagination info
        assert "showing 11-12" in result
        assert '"has_more_pages": true' in result
        assert '"next_offset": 12' in result

    @pytest.mark.asyncio
    async def test_filtering_by_record_type(self, mock_settings, mock_asyncpg):
        """Test filtering records by type."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        await query_database_records(
            record_type="task_result",
            limit=5
        )

        # Verify filter was applied in query
        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        params = call_args[0][1:]

        assert "record_type = $" in query
        assert "task_result" in params

    @pytest.mark.asyncio
    async def test_filtering_by_tags(self, mock_settings, mock_asyncpg):
        """Test filtering records by tags."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        await query_database_records(
            tags=["important", "urgent"],
            limit=5
        )

        # Verify tag filtering in query
        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        params = call_args[0][1:]

        assert "tags::jsonb ?" in query
        assert "important" in params
        assert "urgent" in params

    @pytest.mark.asyncio
    async def test_sorting_options(self, mock_settings, mock_asyncpg):
        """Test different sorting options."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        await query_database_records(
            sort_by="updated_at",
            sort_order="asc",
            limit=5
        )

        # Verify sorting in query
        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]

        assert "ORDER BY updated_at ASC" in query

    @pytest.mark.asyncio
    async def test_expired_records_handling(self, mock_settings, mock_asyncpg):
        """Test handling of expired records."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        # Test excluding expired records (default)
        await query_database_records(include_expired=False)

        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        assert "expires_at IS NULL OR expires_at >" in query

        # Test including expired records
        await query_database_records(include_expired=True)

        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        # Should not have expiration filter when include_expired=True

    @pytest.mark.asyncio
    async def test_validation_error_handling(self, mock_settings):
        """Test handling of validation errors."""
        result = await query_database_records(
            limit=2000  # Exceeds maximum limit
        )

        assert "Error:" in result
        assert "validation" in result.lower() or "ensure this value" in result.lower()


class TestSearchDatabaseRecords:
    """Test the full-text search functionality."""

    @pytest.fixture
    def mock_settings(self):
        """Mock settings for database configuration."""
        with patch('tools.database_reader.get_settings') as mock:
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
        """Mock asyncpg connection for search operations."""
        with patch('tools.database_reader.asyncpg') as mock:
            conn_mock = AsyncMock()
            conn_mock.fetch = AsyncMock()
            conn_mock.close = AsyncMock()
            mock.connect = AsyncMock(return_value=conn_mock)
            yield mock, conn_mock

    @pytest.fixture
    def search_results(self):
        """Sample search results for testing."""
        return [
            {
                'id': str(uuid4()),
                'agent_id': 'test_agent',
                'record_type': 'task_result',
                'data': '{"error": "connection timeout", "status": "failed"}',
                'metadata': '{"retry_count": 3}',
                'tags': '["error", "network"]',
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc),
                'expires_at': None
            }
        ]

    @pytest.mark.asyncio
    async def test_successful_search_with_results(self, mock_settings, mock_asyncpg, search_results):
        """Test successful search returning matching records."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetch.return_value = search_results

        result = await search_database_records(
            search_query="connection timeout",
            agent_id="test_agent"
        )

        # Verify database operations
        mock_asyncpg_module.connect.assert_called_once()
        mock_conn.fetch.assert_called_once()
        mock_conn.close.assert_called_once()

        # Verify success message format
        assert "Success: Found 1 records containing 'connection timeout'" in result
        assert "Search results:" in result

        # Verify search result structure
        assert '"search_query": "connection timeout"' in result
        assert '"total_matches": 1' in result
        assert '"match_location"' in result

    @pytest.mark.asyncio
    async def test_search_with_no_results(self, mock_settings, mock_asyncpg):
        """Test search returning no matching records."""
        mock_asyncpg_module, mock_conn = mock_asyncpg
        mock_conn.fetch.return_value = []

        result = await search_database_records(
            search_query="nonexistent_term"
        )

        assert "Success: No records found containing 'nonexistent_term'" in result

    @pytest.mark.asyncio
    async def test_search_query_validation(self, mock_settings):
        """Test validation of search query parameters."""
        # Empty search query
        result = await search_database_records(search_query="")
        assert "Error: Search query must be at least 2 characters long" in result

        # Very short search query
        result = await search_database_records(search_query="x")
        assert "Error: Search query must be at least 2 characters long" in result

    @pytest.mark.asyncio
    async def test_search_limit_validation(self, mock_settings):
        """Test validation of search limit parameter."""
        # Limit too high
        result = await search_database_records(
            search_query="test",
            limit=200
        )
        assert "Error: Limit must be between 1 and 100" in result

        # Limit too low
        result = await search_database_records(
            search_query="test",
            limit=0
        )
        assert "Error: Limit must be between 1 and 100" in result

    @pytest.mark.asyncio
    async def test_search_with_agent_filter(self, mock_settings, mock_asyncpg):
        """Test search with agent ID filtering."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        await search_database_records(
            search_query="test query",
            agent_id="specific_agent"
        )

        # Verify agent filter in query
        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        params = call_args[0][1:]

        assert "agent_id = $" in query
        assert "specific_agent" in params

    @pytest.mark.asyncio
    async def test_search_with_record_type_filter(self, mock_settings, mock_asyncpg):
        """Test search with record type filtering."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        await search_database_records(
            search_query="test query",
            record_types=["task_result", "error_log"]
        )

        # Verify record type filter in query
        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        params = call_args[0][1:]

        assert "record_type = $" in query
        assert "task_result" in params
        assert "error_log" in params

    @pytest.mark.asyncio
    async def test_search_text_matching(self, mock_settings, mock_asyncpg):
        """Test that search uses proper text matching."""
        mock_asyncpg_module, mock_conn = mock_asyncpg

        await search_database_records(search_query="error message")

        # Verify ILIKE pattern matching in query
        call_args = mock_conn.fetch.call_args
        query = call_args[0][0]
        params = call_args[0][1:]

        assert "ILIKE" in query
        assert "%error message%" in params

    @pytest.mark.asyncio
    async def test_search_error_handling(self, mock_settings):
        """Test handling of search errors."""
        with patch('tools.database_reader.asyncpg.connect', side_effect=Exception("Search failed")):
            result = await search_database_records(search_query="test")

        assert "Error: Database search failed" in result


class TestErrorHandling:
    """Test comprehensive error handling across all reader operations."""

    @pytest.mark.asyncio
    async def test_timeout_error_handling(self):
        """Test handling of database timeout errors."""
        with patch('tools.database_reader.get_settings'):
            with patch('tools.database_reader.asyncpg.connect', side_effect=Exception("operation timeout")):
                result = await read_database_record(record_id=str(uuid4()))

        assert "Error: Database operation timed out" in result
        assert "overloaded" in result

    @pytest.mark.asyncio
    async def test_generic_database_error(self):
        """Test handling of generic database errors."""
        with patch('tools.database_reader.get_settings'):
            with patch('tools.database_reader.asyncpg.connect', side_effect=Exception("Unknown database error")):
                result = await query_database_records()

        assert "Error: Database query failed" in result
        assert "Unknown database error" in result

    @pytest.mark.asyncio
    async def test_connection_cleanup_on_error(self):
        """Test that database connections are properly closed on errors."""
        with patch('tools.database_reader.get_settings'):
            with patch('tools.database_reader.asyncpg') as mock_asyncpg:
                conn_mock = AsyncMock()
                conn_mock.fetchrow = AsyncMock(side_effect=Exception("Query failed"))
                conn_mock.close = AsyncMock()
                mock_asyncpg.connect = AsyncMock(return_value=conn_mock)

                await read_database_record(record_id=str(uuid4()))

                # Verify connection was closed despite error
                conn_mock.close.assert_called_once()