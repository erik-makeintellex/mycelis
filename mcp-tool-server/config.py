"""
MCP Tool Server Configuration - Environment-based settings management.

This module provides configuration management for the MCP Tool Server using
environment variables and sensible defaults. Handles security settings,
service configuration, and integration parameters.

Configuration Categories:
- Service settings (host, port, workers)
- Security configuration (authentication, rate limiting)
- Integration settings (database, external APIs)
- Logging and monitoring configuration
- Environment-specific overrides
"""

import os
from typing import List, Optional
from pathlib import Path


class Settings:
    """Configuration settings for the MCP Tool Server.
    
    Centralizes all configuration management with environment variable
    support and validation. Provides sensible defaults for all environments
    while allowing production customization.
    
    Environment Variables:
    - MCP_HOST: Service bind host (default: 0.0.0.0)
    - MCP_PORT: Service port (default: 8001)
    - MCP_WORKERS: Number of worker processes (default: 1)
    - MCP_ENVIRONMENT: Deployment environment (default: development)
    - MCP_LOG_LEVEL: Logging level (default: INFO)
    - MCP_INTERNAL_TOKEN: Internal authentication token
    - MCP_ALLOWED_ORIGINS: CORS allowed origins
    - MCP_WORKSPACE_BASE: Base directory for file operations
    """
    
    # Service Configuration
    HOST: str = os.getenv("MCP_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("MCP_PORT", "8001"))
    WORKERS: int = int(os.getenv("MCP_WORKERS", "1"))
    
    # Environment Configuration
    ENVIRONMENT: str = os.getenv("MCP_ENVIRONMENT", "development")
    LOG_LEVEL: str = os.getenv("MCP_LOG_LEVEL", "INFO")
    DEBUG: bool = ENVIRONMENT == "development"
    
    # Security Configuration
    INTERNAL_TOKEN: str = os.getenv(
        "MCP_INTERNAL_TOKEN", 
        "dev_internal_token_change_in_production"
    )
    
    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = [
        origin.strip() 
        for origin in os.getenv("MCP_ALLOWED_ORIGINS", "http://localhost:9000").split(",")
    ]
    
    # Tool Configuration
    WORKSPACE_BASE: str = os.getenv(
        "MCP_WORKSPACE_BASE",
        "/tmp/mcp_workspace"
    )

    # Workspace Configuration
    WORKSPACE_ROOT: str = os.getenv("MCP_WORKSPACE_ROOT", "/tmp/mcp_workspaces")
    MAX_WORKSPACES_PER_AGENT: int = int(os.getenv("MCP_MAX_WORKSPACES_PER_AGENT", "10"))
    DEFAULT_WORKSPACE_QUOTA_GB: int = int(os.getenv("MCP_DEFAULT_WORKSPACE_QUOTA_GB", "1"))
    
    # Rate Limiting Configuration
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = int(os.getenv("MCP_RATE_LIMIT_RPM", "60"))
    RATE_LIMIT_BURST: int = int(os.getenv("MCP_RATE_LIMIT_BURST", "10"))
    
    # Tool Execution Configuration
    TOOL_EXECUTION_TIMEOUT: int = int(os.getenv("MCP_TOOL_TIMEOUT", "30"))
    MAX_FILE_SIZE_MB: float = float(os.getenv("MCP_MAX_FILE_SIZE_MB", "10.0"))
    
    # External API Configuration
    SEARCH_API_KEY: Optional[str] = os.getenv("MCP_SEARCH_API_KEY")
    SEARCH_API_PROVIDER: str = os.getenv("MCP_SEARCH_API_PROVIDER", "duckduckgo")
    
    # Database Configuration (for tool data storage)
    DATABASE_URL: str = os.getenv(
        "MCP_DATABASE_URL",
        "postgresql://mycelis:mycelis_dev_password@localhost:5432/mycelis"
    )

    # Parse database components for asyncpg
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", "5432"))
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "mycelis")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "mycelis_dev_password")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "mycelis")
    
    # Logging Configuration
    LOG_FORMAT: str = os.getenv(
        "MCP_LOG_FORMAT",
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    LOG_FILE: Optional[str] = os.getenv("MCP_LOG_FILE")
    
    # Health Check Configuration
    HEALTH_CHECK_TIMEOUT: int = int(os.getenv("MCP_HEALTH_TIMEOUT", "5"))
    
    @classmethod
    def validate_configuration(cls) -> List[str]:
        """Validate configuration settings and return any errors.
        
        Performs comprehensive validation of all configuration settings
        to ensure the service can start successfully. Returns a list of
        validation errors that must be addressed.
        
        :return: List of validation error messages
        :rtype: List[str]
        """
        errors = []
        
        # Validate port range
        if not (1 <= cls.PORT <= 65535):
            errors.append(f"Invalid port {cls.PORT}. Must be between 1 and 65535.")
        
        # Validate worker count
        if cls.WORKERS < 1:
            errors.append(f"Invalid worker count {cls.WORKERS}. Must be at least 1.")
        
        # Validate environment
        valid_environments = ["development", "staging", "production"]
        if cls.ENVIRONMENT not in valid_environments:
            errors.append(f"Invalid environment '{cls.ENVIRONMENT}'. Must be one of: {valid_environments}")
        
        # Validate log level
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if cls.LOG_LEVEL.upper() not in valid_log_levels:
            errors.append(f"Invalid log level '{cls.LOG_LEVEL}'. Must be one of: {valid_log_levels}")
        
        # Validate internal token for production
        if cls.ENVIRONMENT == "production" and cls.INTERNAL_TOKEN == "dev_internal_token_change_in_production":
            errors.append("Production environment requires a secure INTERNAL_TOKEN")
        
        # Validate workspace directory
        try:
            workspace_path = Path(cls.WORKSPACE_BASE)
            workspace_path.mkdir(parents=True, exist_ok=True)
            if not workspace_path.is_dir():
                errors.append(f"Workspace base '{cls.WORKSPACE_BASE}' is not a directory")
        except Exception as e:
            errors.append(f"Cannot create workspace directory '{cls.WORKSPACE_BASE}': {str(e)}")
        
        # Validate rate limiting settings
        if cls.RATE_LIMIT_REQUESTS_PER_MINUTE < 1:
            errors.append("Rate limit requests per minute must be at least 1")
        
        if cls.RATE_LIMIT_BURST < 1:
            errors.append("Rate limit burst must be at least 1")
        
        # Validate timeout settings
        if cls.TOOL_EXECUTION_TIMEOUT < 1:
            errors.append("Tool execution timeout must be at least 1 second")
        
        if cls.HEALTH_CHECK_TIMEOUT < 1:
            errors.append("Health check timeout must be at least 1 second")
        
        # Validate file size limits
        if cls.MAX_FILE_SIZE_MB <= 0:
            errors.append("Maximum file size must be greater than 0 MB")
        
        return errors
    
    @classmethod
    def get_configuration_summary(cls) -> dict:
        """Get a summary of current configuration for logging and debugging.
        
        Returns a dictionary containing all non-sensitive configuration
        values for logging during startup and debugging purposes.
        
        :return: Configuration summary dictionary
        :rtype: dict
        """
        return {
            "service": {
                "host": cls.HOST,
                "port": cls.PORT,
                "workers": cls.WORKERS,
                "environment": cls.ENVIRONMENT,
                "debug": cls.DEBUG
            },
            "security": {
                "internal_token_configured": bool(cls.INTERNAL_TOKEN),
                "allowed_origins": cls.ALLOWED_ORIGINS
            },
            "tools": {
                "workspace_base": cls.WORKSPACE_BASE,
                "execution_timeout": cls.TOOL_EXECUTION_TIMEOUT,
                "max_file_size_mb": cls.MAX_FILE_SIZE_MB
            },
            "rate_limiting": {
                "requests_per_minute": cls.RATE_LIMIT_REQUESTS_PER_MINUTE,
                "burst": cls.RATE_LIMIT_BURST
            },
            "external_apis": {
                "search_provider": cls.SEARCH_API_PROVIDER,
                "search_api_configured": bool(cls.SEARCH_API_KEY)
            },
            "logging": {
                "level": cls.LOG_LEVEL,
                "file": cls.LOG_FILE
            }
        }


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the global settings instance.

    Provides access to the configuration settings for dependency injection
    and modular access throughout the application.

    :return: Global settings instance
    :rtype: Settings
    """
    return settings


# Validate configuration on import
validation_errors = settings.validate_configuration()
if validation_errors:
    error_message = "Configuration validation failed:\n" + "\n".join(f"  - {error}" for error in validation_errors)
    raise ValueError(error_message)