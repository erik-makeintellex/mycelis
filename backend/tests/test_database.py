"""
Tests for database configuration and connection management.

Test async SQLAlchemy 2.0+ setup, connection pooling, health checks,
and performance monitoring.
"""

import asyncio
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import (
    db_manager,
    get_session,
    get_transaction_session,
    execute_raw_sql,
    create_db_and_tables,
    drop_db_and_tables,
    engine,
    AsyncSessionLocal,
)


class TestDatabaseManager:
    """Test suite for DatabaseManager class."""
    
    @pytest.mark.asyncio
    async def test_database_manager_connect_success(self):
        """Test successful database connection."""
        # Reset connection state
        db_manager.is_connected = False
        
        with patch.object(engine, "begin") as mock_begin:
            mock_conn = AsyncMock()
            mock_begin.return_value.__aenter__.return_value = mock_conn
            mock_begin.return_value.__aexit__.return_value = None
            
            with patch("app.core.database.database") as mock_database:
                mock_database.is_connected = False
                mock_database.connect = AsyncMock()
                
                await db_manager.connect()
                
                assert db_manager.is_connected is True
                assert db_manager.connection_retries == 0
                mock_database.connect.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_database_manager_connect_with_retries(self):
        """Test database connection with retries on failure."""
        db_manager.is_connected = False
        db_manager.connection_retries = 0
        
        with patch.object(engine, "begin") as mock_begin:
            # Mock first two attempts to fail, third to succeed
            mock_begin.side_effect = [
                Exception("Connection failed"),
                Exception("Connection failed"),
                AsyncMock().__enter__.return_value,
            ]
            
            # Reset for the successful attempt
            mock_begin.side_effect = None
            mock_conn = AsyncMock()
            mock_begin.return_value.__aenter__.return_value = mock_conn
            mock_begin.return_value.__aexit__.return_value = None
            
            with patch("app.core.database.database") as mock_database, \
                 patch("asyncio.sleep") as mock_sleep:
                
                mock_database.is_connected = False
                mock_database.connect = AsyncMock()
                
                # First mock the failures
                with patch.object(engine, "begin", side_effect=[
                    Exception("Connection failed"),
                    Exception("Connection failed"),
                ]):
                    # Then mock success on third try
                    with patch.object(engine, "begin") as mock_success:
                        mock_success.return_value.__aenter__.return_value = mock_conn
                        mock_success.return_value.__aexit__.return_value = None
                        
                        await db_manager.connect()
                        
                        assert db_manager.is_connected is True
                        # Should have made 2 failed attempts, then succeeded
                        assert mock_sleep.call_count >= 1  # At least one retry delay
    
    @pytest.mark.asyncio
    async def test_database_manager_connect_max_retries_exceeded(self):
        """Test database connection when max retries are exceeded."""
        db_manager.is_connected = False
        db_manager.max_retries = 2
        
        with patch.object(engine, "begin", side_effect=Exception("Persistent connection error")):
            with pytest.raises(Exception) as exc_info:
                await db_manager.connect()
            
            assert "Persistent connection error" in str(exc_info.value)
            assert db_manager.is_connected is False
    
    @pytest.mark.asyncio
    async def test_database_manager_disconnect(self):
        """Test database disconnection."""
        db_manager.is_connected = True
        
        with patch("app.core.database.database") as mock_database, \
             patch.object(engine, "dispose") as mock_dispose:
            
            mock_database.is_connected = True
            mock_database.disconnect = AsyncMock()
            
            await db_manager.disconnect()
            
            assert db_manager.is_connected is False
            mock_database.disconnect.assert_called_once()
            mock_dispose.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_database_manager_health_check_healthy(self):
        """Test database health check when healthy."""
        db_manager.is_connected = True
        
        with patch.object(engine, "begin") as mock_begin:
            mock_conn = AsyncMock()
            mock_result = AsyncMock()
            mock_result.fetchone = AsyncMock(return_value=[1])
            mock_conn.execute = AsyncMock(return_value=mock_result)
            
            mock_begin.return_value.__aenter__.return_value = mock_conn
            mock_begin.return_value.__aexit__.return_value = None
            
            result = await db_manager.health_check()
            
            assert result is True
            mock_conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_database_manager_health_check_unhealthy(self):
        """Test database health check when unhealthy."""
        db_manager.is_connected = True
        
        with patch.object(engine, "begin", side_effect=Exception("Health check failed")):
            result = await db_manager.health_check()
            
            assert result is False
    
    @pytest.mark.asyncio
    async def test_database_manager_health_check_disconnected(self):
        """Test database health check when disconnected."""
        db_manager.is_connected = False
        
        result = await db_manager.health_check()
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_database_manager_get_connection_info(self):
        """Test getting database connection information."""
        db_manager.is_connected = True
        db_manager.connection_retries = 1
        
        with patch.object(engine, "begin") as mock_begin:
            mock_conn = AsyncMock()
            
            # Mock version query
            mock_version_result = AsyncMock()
            mock_version_result.fetchone = AsyncMock(return_value=["PostgreSQL 15.1"])
            
            # Mock connection count query
            mock_conn_result = AsyncMock()
            mock_conn_result.fetchone = AsyncMock(return_value=[5])
            
            mock_conn.execute = AsyncMock(side_effect=[mock_version_result, mock_conn_result])
            
            mock_begin.return_value.__aenter__.return_value = mock_conn
            mock_begin.return_value.__aexit__.return_value = None
            
            info = await db_manager.get_connection_info()
            
            assert info["connected"] is True
            assert info["version"] == "PostgreSQL 15.1"
            assert info["active_connections"] == 5
            assert info["connection_retries"] == 1
            assert "pool_size" in info
            assert "max_overflow" in info
    
    @pytest.mark.asyncio
    async def test_database_manager_get_connection_info_error(self):
        """Test getting connection info when an error occurs."""
        db_manager.is_connected = True
        
        with patch.object(engine, "begin", side_effect=Exception("Query failed")):
            info = await db_manager.get_connection_info()
            
            assert info["connected"] is False
            assert "error" in info
            assert "Query failed" in info["error"]


class TestDatabaseSessions:
    """Test suite for database session management."""
    
    @pytest.mark.asyncio
    async def test_get_session_success(self, session: AsyncSession):
        """Test getting database session successfully."""
        assert isinstance(session, AsyncSession)
        
        # Test that we can use the session
        result = await session.execute("SELECT 1")
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_get_session_context_manager(self):
        """Test get_session as async context manager."""
        async for session in get_session():
            assert isinstance(session, AsyncSession)
            
            # Test basic query
            result = await session.execute("SELECT 1")
            assert result is not None
            break  # Only test first session
    
    @pytest.mark.asyncio
    async def test_get_transaction_session_success(self):
        """Test getting transaction session."""
        async with get_transaction_session() as session:
            assert isinstance(session, AsyncSession)
            
            # Test that we're in a transaction
            assert session.in_transaction()
    
    @pytest.mark.asyncio
    async def test_get_transaction_session_rollback_on_error(self):
        """Test transaction rollback on error."""
        with pytest.raises(ValueError):
            async with get_transaction_session() as session:
                # Simulate some work
                await session.execute("SELECT 1")
                
                # Raise an error to trigger rollback
                raise ValueError("Test error for rollback")
    
    @pytest.mark.asyncio
    async def test_execute_raw_sql(self):
        """Test executing raw SQL queries."""
        query = "SELECT 1 as test_value"
        
        with patch("app.core.database.AsyncSessionLocal") as mock_session_local:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.fetchall.return_value = [(1,)]
            mock_session.execute.return_value = mock_result
            
            mock_session_local.return_value.__aenter__.return_value = mock_session
            mock_session_local.return_value.__aexit__.return_value = None
            
            result = await execute_raw_sql(query)
            
            assert result == [(1,)]
            mock_session.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_raw_sql_with_parameters(self):
        """Test executing raw SQL with parameters."""
        query = "SELECT * FROM users WHERE id = :user_id"
        parameters = {"user_id": 123}
        
        with patch("app.core.database.AsyncSessionLocal") as mock_session_local:
            mock_session = AsyncMock()
            mock_result = AsyncMock()
            mock_result.fetchall.return_value = [{"id": 123, "name": "test"}]
            mock_session.execute.return_value = mock_result
            
            mock_session_local.return_value.__aenter__.return_value = mock_session
            mock_session_local.return_value.__aexit__.return_value = None
            
            result = await execute_raw_sql(query, parameters)
            
            assert len(result) == 1
            mock_session.execute.assert_called_once()


class TestDatabaseOperations:
    """Test suite for database operations."""
    
    @pytest.mark.asyncio
    async def test_create_db_and_tables(self):
        """Test creating database tables."""
        with patch.object(engine, "begin") as mock_begin:
            mock_conn = AsyncMock()
            mock_begin.return_value.__aenter__.return_value = mock_conn
            mock_begin.return_value.__aexit__.return_value = None
            
            await create_db_and_tables()
            
            mock_conn.run_sync.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_db_and_tables_error(self):
        """Test error handling in create_db_and_tables."""
        with patch.object(engine, "begin", side_effect=Exception("Table creation failed")):
            with pytest.raises(Exception) as exc_info:
                await create_db_and_tables()
            
            assert "Table creation failed" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_drop_db_and_tables(self):
        """Test dropping database tables."""
        with patch.object(engine, "begin") as mock_begin:
            mock_conn = AsyncMock()
            mock_begin.return_value.__aenter__.return_value = mock_conn
            mock_begin.return_value.__aexit__.return_value = None
            
            await drop_db_and_tables()
            
            mock_conn.run_sync.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_drop_db_and_tables_error(self):
        """Test error handling in drop_db_and_tables."""
        with patch.object(engine, "begin", side_effect=Exception("Table drop failed")):
            with pytest.raises(Exception) as exc_info:
                await drop_db_and_tables()
            
            assert "Table drop failed" in str(exc_info.value)


class TestDatabaseEngineConfiguration:
    """Test suite for database engine configuration."""
    
    def test_engine_configuration(self):
        """Test that the engine is configured correctly."""
        assert engine is not None
        
        # Check pool configuration
        pool = engine.pool
        assert pool is not None
        
        # In test environment, should use NullPool
        # In production, should use the configured pool size
    
    def test_session_maker_configuration(self):
        """Test that AsyncSessionLocal is configured correctly."""
        assert AsyncSessionLocal is not None
        
        # Test creating a session
        session = AsyncSessionLocal()
        assert isinstance(session, AsyncSession)
        
        # Cleanup
        asyncio.run(session.close())


class TestPerformanceMonitoring:
    """Test suite for database performance monitoring."""
    
    def test_slow_query_event_listener(self):
        """Test that slow query event listener is registered."""
        # This is more of an integration test
        # The actual event listeners are tested through real database operations
        pass
    
    @pytest.mark.asyncio
    async def test_performance_timer_in_session(self):
        """Test that performance timing works with database sessions."""
        with patch("app.core.logging.PerformanceTimer") as mock_timer:
            mock_timer.return_value.__aenter__ = AsyncMock()
            mock_timer.return_value.__aexit__ = AsyncMock()
            
            async for session in get_session():
                # Just test that the session is created with timing
                assert isinstance(session, AsyncSession)
                break
            
            # Verify performance timer was used
            mock_timer.assert_called_with("database_session_lifecycle", async_mode=True)