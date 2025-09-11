"""
Tests for core configuration module.

Test Pydantic v2 settings validation, environment variable loading,
and configuration validation logic.
"""

import os
import pytest
from unittest.mock import patch
from pydantic import ValidationError

from app.core.config import Settings


@pytest.fixture
def clean_env():
    """Fixture to provide clean environment for each test."""
    original_env = dict(os.environ)
    yield
    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)


@pytest.fixture
def minimal_env():
    """Fixture providing minimal required environment variables."""
    return {
        "SECRET_KEY": "test_secret_key_that_is_long_enough_for_validation",
        "POSTGRES_PASSWORD": "test_password",
    }


class TestSettings:
    """Test suite for application settings."""
    
    def test_default_settings(self, clean_env, minimal_env):
        """Test default settings without environment variables."""
        with patch.dict(os.environ, minimal_env, clear=True):
            settings = Settings()
            
            assert settings.PROJECT_NAME == "MYCELIS Platform"
            assert settings.VERSION == "0.1.0"
            assert settings.DEBUG is False
            assert settings.ENVIRONMENT == "development"
            assert settings.AI_MODE == "local"
            assert settings.AIR_GAPPED is False
            assert settings.LOG_FORMAT == "json"
            assert settings.LOG_LEVEL == "INFO"
    
    def test_secret_key_validation(self, clean_env):
        """Test SECRET_KEY length validation."""
        short_key = "short_key"
        
        # Should raise validation error for short key
        with patch.dict(os.environ, {"SECRET_KEY": short_key, "POSTGRES_PASSWORD": "test_password"}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            
            error = exc_info.value.errors()[0]
            assert "must be at least 32 characters" in error["msg"]
    
    def test_air_gapped_mode_validation(self, clean_env):
        """Test air-gapped mode validation with cloud AI mode."""
        # Should raise validation error when AIR_GAPPED=True and AI_MODE=cloud
        test_env = {
            "SECRET_KEY": "test_secret_key_that_is_long_enough_for_validation",
            "POSTGRES_PASSWORD": "test_password",
            "AIR_GAPPED": "true",
            "AI_MODE": "cloud",
        }
        
        with patch.dict(os.environ, test_env, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            
            error = exc_info.value.errors()[0]
            assert "Cannot use cloud AI mode when AIR_GAPPED is enabled" in error["msg"]
    
    def test_allowed_hosts_parsing_string(self, clean_env):
        """Test ALLOWED_HOSTS parsing from comma-separated string."""
        hosts_string = "http://localhost:3000,https://example.com,http://127.0.0.1:5173"
        test_env = {
            "SECRET_KEY": "test_secret_key_that_is_long_enough_for_validation",
            "POSTGRES_PASSWORD": "test_password",
            "ALLOWED_HOSTS": hosts_string,
        }
        
        with patch.dict(os.environ, test_env, clear=True):
            settings = Settings()
            
            expected_hosts = [
                "http://localhost:3000",
                "https://example.com", 
                "http://127.0.0.1:5173",
            ]
            
            assert settings.ALLOWED_HOSTS == expected_hosts
    
    def test_allowed_hosts_parsing_list(self):
        """Test ALLOWED_HOSTS parsing from list."""
        hosts_list = ["http://localhost:3000", "https://example.com"]
        
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            ALLOWED_HOSTS=hosts_list,
        )
        
        assert settings.ALLOWED_HOSTS == hosts_list
    
    def test_database_url_computed_field(self):
        """Test DATABASE_URL computed field construction."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_USER="testuser",
            POSTGRES_PASSWORD="testpass",
            POSTGRES_SERVER="testhost",
            POSTGRES_PORT=5433,
            POSTGRES_DB="testdb",
        )
        
        expected_url = "postgresql+asyncpg://testuser:testpass@testhost:5433/testdb"
        assert settings.DATABASE_URL == expected_url
    
    def test_environment_based_settings(self):
        """Test settings change based on environment."""
        # Test production environment
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            ENVIRONMENT="production",
        )
        
        assert settings.is_production() is True
        assert settings.ENVIRONMENT == "production"
        
        # Test development environment
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            ENVIRONMENT="development",
        )
        
        assert settings.is_production() is False
        assert settings.ENVIRONMENT == "development"
    
    def test_log_config_generation(self):
        """Test log configuration generation."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            LOG_LEVEL="DEBUG",
            LOG_FORMAT="json",
        )
        
        log_config = settings.get_log_config()
        
        assert log_config["version"] == 1
        assert log_config["disable_existing_loggers"] is False
        assert "json" in log_config["formatters"]
        assert "text" in log_config["formatters"]
        assert "console" in log_config["handlers"]
        assert log_config["root"]["level"] == "DEBUG"
        
        # Test specific logger configurations
        assert "uvicorn" in log_config["loggers"]
        assert "sqlalchemy.engine" in log_config["loggers"]
    
    def test_ai_configuration_modes(self):
        """Test AI configuration for different modes."""
        # Test local mode
        local_settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            AI_MODE="local",
        )
        
        assert local_settings.AI_MODE == "local"
        assert local_settings.OLLAMA_URL == "http://localhost:11434"
        assert local_settings.LOCAL_AI_URL == "http://localhost:8080"
        
        # Test cloud mode
        cloud_settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            AI_MODE="cloud",
            OPENAI_API_KEY="test-openai-key",
            ANTHROPIC_API_KEY="test-anthropic-key",
        )
        
        assert cloud_settings.AI_MODE == "cloud"
        assert cloud_settings.OPENAI_API_KEY == "test-openai-key"
        assert cloud_settings.ANTHROPIC_API_KEY == "test-anthropic-key"
        assert cloud_settings.OPENAI_MODEL == "gpt-4"
        assert cloud_settings.ANTHROPIC_MODEL == "claude-3-sonnet-20240229"
    
    def test_performance_settings(self):
        """Test performance-related settings."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            DB_POOL_SIZE=20,
            DB_MAX_OVERFLOW=30,
            DB_POOL_TIMEOUT=45,
            MAX_CONCURRENT_AI_REQUESTS=10,
            REQUEST_RATE_LIMIT=200,
        )
        
        assert settings.DB_POOL_SIZE == 20
        assert settings.DB_MAX_OVERFLOW == 30
        assert settings.DB_POOL_TIMEOUT == 45
        assert settings.MAX_CONCURRENT_AI_REQUESTS == 10
        assert settings.REQUEST_RATE_LIMIT == 200
    
    def test_redis_configuration(self):
        """Test Redis configuration settings."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            REDIS_URL="redis://testhost:6380/2",
            REDIS_MAX_CONNECTIONS=20,
            REDIS_SOCKET_TIMEOUT=10,
            REDIS_CONNECTION_TIMEOUT=8,
            LEADER_ELECTION_TTL=60,
            LEADER_HEARTBEAT_INTERVAL=20,
        )
        
        assert settings.REDIS_URL == "redis://testhost:6380/2"
        assert settings.REDIS_MAX_CONNECTIONS == 20
        assert settings.REDIS_SOCKET_TIMEOUT == 10
        assert settings.REDIS_CONNECTION_TIMEOUT == 8
        assert settings.LEADER_ELECTION_TTL == 60
        assert settings.LEADER_HEARTBEAT_INTERVAL == 20
    
    def test_nats_configuration(self):
        """Test NATS configuration settings."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            NATS_URL="nats://testhost:4223",
            NATS_MAX_RECONNECT_ATTEMPTS=5,
            NATS_RECONNECT_TIME_WAIT=5,
        )
        
        assert settings.NATS_URL == "nats://testhost:4223"
        assert settings.NATS_MAX_RECONNECT_ATTEMPTS == 5
        assert settings.NATS_RECONNECT_TIME_WAIT == 5
    
    def test_security_settings(self):
        """Test security-related settings."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            ACCESS_TOKEN_EXPIRE_MINUTES=60,
            REFRESH_TOKEN_EXPIRE_DAYS=14,
            HEALTH_CHECK_TIMEOUT=20,
        )
        
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 60
        assert settings.REFRESH_TOKEN_EXPIRE_DAYS == 14
        assert settings.HEALTH_CHECK_TIMEOUT == 20
    
    def test_metrics_settings(self):
        """Test metrics and monitoring settings."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            ENABLE_METRICS=True,
            METRICS_PORT=9091,
            ENABLE_CORRELATION_ID=True,
        )
        
        assert settings.ENABLE_METRICS is True
        assert settings.METRICS_PORT == 9091
        assert settings.ENABLE_CORRELATION_ID is True
    
    def test_ai_timeout_settings(self):
        """Test AI request timeout settings."""
        settings = Settings(
            SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
            POSTGRES_PASSWORD="test_password",
            AI_REQUEST_TIMEOUT=600,
            AI_MAX_RETRIES=5,
        )
        
        assert settings.AI_REQUEST_TIMEOUT == 600
        assert settings.AI_MAX_RETRIES == 5
    
    def test_invalid_environment_value(self, clean_env):
        """Test validation of invalid environment value."""
        test_env = {
            "SECRET_KEY": "test_secret_key_that_is_long_enough_for_validation",
            "POSTGRES_PASSWORD": "test_password",
            "ENVIRONMENT": "invalid_env",
        }
        
        with patch.dict(os.environ, test_env, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            
            error = exc_info.value.errors()[0]
            assert "Input should be 'development', 'staging' or 'production'" in error["msg"]
    
    def test_invalid_ai_mode(self):
        """Test validation of invalid AI mode."""
        with pytest.raises(ValidationError) as exc_info:
            Settings(
                SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
                POSTGRES_PASSWORD="test_password",
                AI_MODE="invalid_mode",
            )
        
        error = exc_info.value.errors()[0]
        assert "Input should be 'local', 'cloud' or 'hybrid'" in error["msg"]
    
    def test_invalid_log_level(self):
        """Test validation of invalid log level."""
        with pytest.raises(ValidationError) as exc_info:
            Settings(
                SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
                POSTGRES_PASSWORD="test_password",
                LOG_LEVEL="INVALID_LEVEL",
            )
        
        error = exc_info.value.errors()[0]
        assert "Input should be 'DEBUG', 'INFO', 'WARNING', 'ERROR' or 'CRITICAL'" in error["msg"]
    
    def test_invalid_log_format(self):
        """Test validation of invalid log format."""
        with pytest.raises(ValidationError) as exc_info:
            Settings(
                SECRET_KEY="test_secret_key_that_is_long_enough_for_validation",
                POSTGRES_PASSWORD="test_password",
                LOG_FORMAT="invalid_format",
            )
        
        error = exc_info.value.errors()[0]
        assert "Input should be 'json' or 'text'" in error["msg"]