"""
Database Configuration and Connection Management.

Async PostgreSQL connection with SQLAlchemy 2.0+ support.
Connection pooling, health checks, and performance monitoring.
"""

import asyncio
import contextlib
import time
from typing import AsyncGenerator, Optional

from databases import Database
from sqlalchemy import MetaData, event, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.logging import get_logger, PerformanceTimer

logger = get_logger(__name__)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


# Create async engine with connection pooling
if settings.ENVIRONMENT in ("test", "testing"):
    # Use NullPool in testing to avoid connection issues
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        future=True,
        poolclass=NullPool,
    )
else:
    # Use connection pooling in production
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        future=True,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        pool_timeout=settings.DB_POOL_TIMEOUT,
        pool_pre_ping=True,  # Validate connections before use
        pool_recycle=3600,   # Recycle connections every hour
    )

# Create async session maker
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# Database instance for direct queries (legacy support)
database = Database(settings.DATABASE_URL)

# Metadata for migrations
metadata = MetaData()


# Event listeners for performance monitoring
@event.listens_for(engine.sync_engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Log query start time."""
    context._query_start_time = time.time()


@event.listens_for(engine.sync_engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Log query execution time."""
    if hasattr(context, '_query_start_time'):
        duration = (time.time() - context._query_start_time) * 1000
        if duration > 1000:  # Log slow queries (>1 second)
            logger.warning(
                "slow_query_detected",
                query=statement[:200] + "..." if len(statement) > 200 else statement,
                duration_ms=round(duration, 2),
                parameters=str(parameters)[:500] if parameters else None,
            )


class DatabaseManager:
    """Database connection manager with health checks and lifecycle management."""
    
    def __init__(self):
        self.is_connected = False
        self.connection_retries = 0
        self.max_retries = 3
        
    async def connect(self) -> None:
        """Initialize database connection."""
        if self.is_connected:
            return
            
        logger.info("database_connection_starting")
        
        retry_count = 0
        while retry_count < self.max_retries:
            try:
                # Test connection with a simple query
                async with engine.begin() as conn:
                    await conn.execute(text("SELECT 1"))
                
                # Connect legacy database instance
                if not database.is_connected:
                    await database.connect()
                
                self.is_connected = True
                self.connection_retries = retry_count
                
                logger.info(
                    "database_connection_successful",
                    retries=retry_count,
                    pool_size=settings.DB_POOL_SIZE,
                    max_overflow=settings.DB_MAX_OVERFLOW,
                )
                return
                
            except Exception as e:
                retry_count += 1
                logger.warning(
                    "database_connection_failed",
                    error=str(e),
                    retry_count=retry_count,
                    max_retries=self.max_retries,
                )
                
                if retry_count < self.max_retries:
                    await asyncio.sleep(2 ** retry_count)  # Exponential backoff
                else:
                    logger.error(
                        "database_connection_exhausted_retries",
                        error=str(e),
                        total_retries=retry_count,
                    )
                    raise
    
    async def disconnect(self) -> None:
        """Close database connection."""
        if not self.is_connected:
            return
            
        logger.info("database_disconnection_starting")
        
        try:
            # Disconnect legacy database instance
            if database.is_connected:
                await database.disconnect()
            
            # Close async engine
            await engine.dispose()
            
            self.is_connected = False
            logger.info("database_disconnection_successful")
            
        except Exception as e:
            logger.error(
                "database_disconnection_failed",
                error=str(e),
            )
            raise
    
    async def health_check(self, timeout: float = 5.0) -> bool:
        """
        Perform database health check.
        
        Args:
            timeout: Maximum time to wait for response
        
        Returns:
            True if database is healthy, False otherwise
        """
        if not self.is_connected:
            return False
        
        try:
            async with asyncio.timeout(timeout):
                async with engine.begin() as conn:
                    result = await conn.execute(text("SELECT 1"))
                    result.fetchone()  # This is synchronous, not awaitable
            return True
            
        except Exception as e:
            logger.warning(
                "database_health_check_failed",
                error=str(e),
                timeout=timeout,
            )
            return False
    
    async def get_connection_info(self) -> dict:
        """Get database connection information."""
        try:
            async with engine.begin() as conn:
                # Get database version
                version_result = await conn.execute(text("SELECT version()"))
                version = version_result.fetchone()  # Synchronous call
                
                # Get connection count
                conn_result = await conn.execute(
                    text("SELECT count(*) FROM pg_stat_activity WHERE state = 'active'")
                )
                active_connections = conn_result.fetchone()  # Synchronous call
                
                return {
                    "connected": self.is_connected,
                    "version": version[0] if version else "unknown",
                    "active_connections": active_connections[0] if active_connections else 0,
                    "pool_size": settings.DB_POOL_SIZE,
                    "max_overflow": settings.DB_MAX_OVERFLOW,
                    "connection_retries": self.connection_retries,
                }
                
        except Exception as e:
            logger.error(
                "database_connection_info_failed",
                error=str(e),
            )
            return {
                "connected": False,
                "error": str(e),
            }


# Global database manager instance
db_manager = DatabaseManager()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get database session with performance tracking.
    
    Usage:
        @router.get("/")
        async def read_items(session: AsyncSession = Depends(get_session)):
            # Use session here
    """
    async with PerformanceTimer("database_session_lifecycle", async_mode=True):
        async with AsyncSessionLocal() as session:
            try:
                logger.debug("database_session_created")
                yield session
                
                # Commit any pending changes
                if session.in_transaction():
                    await session.commit()
                    logger.debug("database_session_committed")
                    
            except Exception as e:
                # Rollback on error
                if session.in_transaction():
                    await session.rollback()
                    logger.warning(
                        "database_session_rolled_back",
                        error=str(e),
                        error_type=type(e).__name__,
                    )
                raise
            finally:
                await session.close()
                logger.debug("database_session_closed")


@contextlib.asynccontextmanager
async def get_transaction_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get a database session within an explicit transaction.
    
    Usage:
        async with get_transaction_session() as session:
            # All operations within this block are in a transaction
            # Automatically commits on success, rolls back on error
    """
    async with PerformanceTimer("database_transaction", async_mode=True):
        async with AsyncSessionLocal() as session:
            async with session.begin():
                try:
                    logger.debug("database_transaction_started")
                    yield session
                    logger.debug("database_transaction_committed")
                except Exception as e:
                    logger.warning(
                        "database_transaction_failed",
                        error=str(e),
                        error_type=type(e).__name__,
                    )
                    raise


async def create_db_and_tables() -> None:
    """Create database tables. Used in migrations."""
    logger.info("database_tables_creation_starting")
    
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("database_tables_creation_successful")
        
    except Exception as e:
        logger.error(
            "database_tables_creation_failed",
            error=str(e),
        )
        raise


async def drop_db_and_tables() -> None:
    """Drop database tables. Used in testing."""
    logger.warning("database_tables_drop_starting")
    
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        
        logger.warning("database_tables_drop_successful")
        
    except Exception as e:
        logger.error(
            "database_tables_drop_failed",
            error=str(e),
        )
        raise


async def execute_raw_sql(query: str, parameters: Optional[dict] = None) -> list:
    """
    Execute raw SQL query with parameters.
    
    Args:
        query: SQL query string
        parameters: Query parameters
    
    Returns:
        List of result rows
    """
    async with PerformanceTimer("database_raw_query", {"query": query[:100]}, async_mode=True):
        async with AsyncSessionLocal() as session:
            result = await session.execute(text(query), parameters or {})
            return result.fetchall()