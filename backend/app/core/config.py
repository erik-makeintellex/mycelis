"""
Core Configuration Settings for MYCELIS Platform.

Environment-based configuration with security-first defaults.
Supports air-gapped operation and local AI model preference.
"""

import os
from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import AnyHttpUrl, PostgresDsn, field_validator, computed_field, ConfigDict
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file=".env",
        extra="ignore"
    )
    
    # Application
    PROJECT_NAME: str = "MYCELIS Platform"
    VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: Literal["development", "staging", "production", "test"] = "development"
    
    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALLOWED_HOSTS: Optional[List[str]] = None
    
    # Database Configuration
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "mycelis"
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str = "mycelis"
    POSTGRES_PORT: int = 5432
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    
    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_MAX_CONNECTIONS: int = 10
    REDIS_SOCKET_TIMEOUT: int = 5
    REDIS_CONNECTION_TIMEOUT: int = 5
    LEADER_ELECTION_TTL: int = 30  # seconds
    LEADER_HEARTBEAT_INTERVAL: int = 10  # seconds
    
    # NATS JetStream Configuration
    NATS_URL: str = "nats://localhost:4222"
    NATS_DOMAIN: str = "mycelis-app"  # JetStream domain for app isolation
    NATS_MAX_RECONNECT_ATTEMPTS: int = 10
    NATS_RECONNECT_TIME_WAIT: int = 2  # seconds
    
    # Logging Configuration
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    LOG_FORMAT: Literal["json", "text"] = "json"
    ENABLE_CORRELATION_ID: bool = True
    
    # AI Configuration
    AI_MODE: Literal["local", "cloud", "hybrid"] = "local"
    OLLAMA_URL: str = "http://localhost:11434"
    AI_REQUEST_TIMEOUT: int = 300  # seconds
    AI_MAX_RETRIES: int = 3
    
    # External AI APIs (optional, for cloud mode)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-sonnet-20240229"
    
    # Security & Operations
    AIR_GAPPED: bool = False  # Disables all external API calls
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    HEALTH_CHECK_TIMEOUT: int = 10  # seconds
    
    # Performance Settings
    MAX_CONCURRENT_AI_REQUESTS: int = 5
    REQUEST_RATE_LIMIT: int = 100  # requests per minute
    
    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """Construct database URL from components."""
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @field_validator("ALLOWED_HOSTS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Union[str, List[str], None]) -> List[str]:
        """Parse CORS origins from environment variable."""
        try:
            if v is None:
                return ["http://localhost:3000", "http://localhost:5173"]  # Default values
            if isinstance(v, str):
                if not v.strip():
                    return ["http://localhost:3000", "http://localhost:5173"]  # Default values
                if v.startswith("[") and v.endswith("]"):
                    # Handle JSON-like format
                    import json
                    return json.loads(v)
                else:
                    # Handle comma-separated format
                    return [i.strip() for i in v.split(",") if i.strip()]
            elif isinstance(v, list):
                return v
            else:
                # Try to convert to string and parse
                return [i.strip() for i in str(v).split(",") if i.strip()]
        except Exception as e:
            raise ValueError(f"Invalid ALLOWED_HOSTS format: {v}. Error: {str(e)}")
        return ["http://localhost:3000", "http://localhost:5173"]  # Fallback default
    
    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Validate secret key length."""
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v
    
    @field_validator("AI_MODE")
    @classmethod
    def validate_ai_mode_compatibility(cls, v: str, info: Any) -> str:
        """Validate AI mode compatibility with air-gapped setting."""
        # Check if AIR_GAPPED is available in the context
        if hasattr(info, 'data') and info.data and info.data.get("AIR_GAPPED", False) and v == "cloud":
            raise ValueError("Cannot use cloud AI mode when AIR_GAPPED is enabled")
        return v
    
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"
    
    def get_log_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "json": {
                    "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                    "format": "%(asctime)s %(name)s %(levelname)s %(message)s",
                },
                "text": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": self.LOG_FORMAT,
                    "level": self.LOG_LEVEL,
                },
            },
            "root": {
                "level": self.LOG_LEVEL,
                "handlers": ["console"],
            },
            "loggers": {
                "uvicorn": {"level": "INFO", "handlers": ["console"], "propagate": False},
                "sqlalchemy.engine": {"level": "WARNING", "handlers": ["console"], "propagate": False},
            },
        }


settings = Settings()