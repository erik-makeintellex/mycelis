"""
Pytest configuration and fixtures for MYCELIS backend tests.

Comprehensive test setup with database, Redis, and mocked external services.
"""

import asyncio
import os
from pathlib import Path
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

# Load test environment variables first
def load_test_env():
    """Load test environment variables from .env.test file."""
    env_test_path = Path(__file__).parent.parent / ".env.test"
    if env_test_path.exists():
        with open(env_test_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, _, value = line.partition("=")
                    os.environ[key] = value

# Load test environment before importing app modules
load_test_env()

# Ensure required test environment variables are set
os.environ.update({
    "SECRET_KEY": "test_secret_key_that_is_long_enough_for_validation_requirements_and_more",
    "POSTGRES_PASSWORD": "mycelis_dev_password",
    "ENVIRONMENT": "test",
    "DEBUG": "true",
    "LOG_LEVEL": "DEBUG",
    "REDIS_URL": "redis://localhost:6379/1",  # Use different DB for tests
    "NATS_URL": "nats://localhost:4222",
    "DATABASE_URL": "postgresql+asyncpg://mycelis:mycelis_dev_password@localhost:5432/mycelis_test",
})

from app.core.config import settings
from app.core.database import get_session, create_db_and_tables, drop_db_and_tables, db_manager
from app.core.logging import configure_logging
from app.main import app
from app.services.leader_election import leader_election

# Initialize logging for tests
configure_logging()


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def setup_test_environment() -> AsyncGenerator[None, None]:
    """Set up the test environment with database and services."""
    # Initialize database
    await db_manager.connect()
    await create_db_and_tables()
    
    yield
    
    # Cleanup
    await drop_db_and_tables()
    await db_manager.disconnect()


@pytest_asyncio.fixture
async def session(setup_test_environment) -> AsyncGenerator[AsyncSession, None]:
    """Get a database session for testing."""
    async for session in get_session():
        yield session


@pytest.fixture
def client(setup_test_environment) -> TestClient:
    """Get a test client for the FastAPI app."""
    return TestClient(app)


@pytest_asyncio.fixture
async def async_client(setup_test_environment) -> AsyncGenerator[AsyncClient, None]:
    """Get an async test client for the FastAPI app."""
    from httpx import ASGITransport
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def mock_redis():
    """Mock Redis client for testing."""
    mock_redis = AsyncMock()
    mock_redis.ping.return_value = "PONG"
    mock_redis.set.return_value = True
    mock_redis.get.return_value = "test_value"
    mock_redis.delete.return_value = 1
    mock_redis.info.return_value = {
        "redis_version": "7.0.0",
        "connected_clients": 1,
        "used_memory_human": "1.00M",
        "uptime_in_days": 1,
    }
    return mock_redis


@pytest.fixture
def mock_nats():
    """Mock NATS client for testing."""
    mock_nc = AsyncMock()
    mock_js = AsyncMock()
    
    # Mock account info
    mock_account_info = MagicMock()
    mock_account_info.streams = 0
    mock_account_info.consumers = 0
    mock_account_info.memory = 0
    mock_account_info.storage = 0
    
    mock_js.account_info.return_value = mock_account_info
    mock_nc.jetstream.return_value = mock_js
    mock_nc.close = AsyncMock()
    
    return mock_nc


@pytest.fixture
def mock_ollama():
    """Mock Ollama API responses."""
    return {
        "models": [
            {"name": "llama2:7b"},
            {"name": "codellama:13b"},
        ]
    }


@pytest.fixture
def mock_localai():
    """Mock LocalAI API responses."""
    return {
        "data": [
            {"id": "gpt-3.5-turbo"},
            {"id": "text-davinci-003"},
        ]
    }


@pytest_asyncio.fixture
async def mock_leader_election():
    """Mock leader election for testing."""
    original_initialize = leader_election.initialize
    original_start = leader_election.start
    original_stop = leader_election.stop
    original_health_check = leader_election.health_check
    
    # Mock methods
    leader_election.initialize = AsyncMock()
    leader_election.start = AsyncMock()
    leader_election.stop = AsyncMock()
    leader_election.health_check = AsyncMock(return_value={
        "running": True,
        "status": "follower",
        "instance_id": "test-instance",
        "hostname": "test-host",
        "current_term": 1,
        "leader_info": None,
        "redis_connected": True,
    })
    
    yield leader_election
    
    # Restore original methods
    leader_election.initialize = original_initialize
    leader_election.start = original_start
    leader_election.stop = original_stop
    leader_election.health_check = original_health_check


# AI Team Engine Testing Fixtures

@pytest.fixture
def ai_model_harness():
    """Provide AI model testing harness."""
    from tests.harnesses.ai_models import create_ollama_test_harness
    harness = create_ollama_test_harness(failure_rate=0.0)
    return harness


@pytest_asyncio.fixture
async def mock_ai_models(ai_model_harness):
    """Mock AI model responses for testing."""
    await ai_model_harness.start_mocking()
    yield ai_model_harness
    ai_model_harness.stop_mocking()


@pytest.fixture
def team_orchestration_mocker():
    """Provide team orchestration testing harness."""
    from tests.harnesses.team_orchestration import TeamExecutionMocker
    mocker = TeamExecutionMocker()
    yield mocker
    mocker.reset_state()


@pytest.fixture
def performance_benchmark():
    """Provide performance benchmarking utilities."""
    from tests.utils.performance import OrchestrationBenchmark
    return OrchestrationBenchmark()


@pytest.fixture
def failure_injector():
    """Provide failure injection utilities."""
    from tests.utils.failure_injection import ServiceFailureInjector
    return ServiceFailureInjector()


@pytest.fixture
def executive_briefing_team_template():
    """Provide executive briefing team template."""
    from tests.fixtures.team_definitions import EXECUTIVE_BRIEFING_TEAM
    return EXECUTIVE_BRIEFING_TEAM


@pytest.fixture
def sample_team_deployment_payload():
    """Provide sample team deployment payload."""
    from tests.fixtures.team_definitions import get_team_deployment_payload
    return get_team_deployment_payload("executive_briefing", "TestCorp")


@pytest.fixture
def sample_task_assignment_payload():
    """Provide sample task assignment payload."""
    from tests.fixtures.team_definitions import get_task_assignment_payload
    return get_task_assignment_payload("executive_briefing")


@pytest.fixture
def override_settings():
    """Override settings for specific tests."""
    def _override(**overrides):
        original_values = {}
        for key, value in overrides.items():
            if hasattr(settings, key):
                original_values[key] = getattr(settings, key)
                setattr(settings, key, value)
        return original_values
    return _override


@pytest.fixture
def restore_settings():
    """Restore original settings after test."""
    def _restore(original_values):
        for key, value in original_values.items():
            setattr(settings, key, value)
    return _restore


@pytest.fixture(autouse=True)
def clear_logs():
    """Clear logs before each test."""
    # Add any log clearing logic here if needed
    yield
    # Cleanup after test if needed


# Pytest markers
pytest_plugins = ["pytest_asyncio"]

# Test configuration
pytestmark = pytest.mark.asyncio