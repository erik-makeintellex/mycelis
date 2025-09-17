"""
Logging Middleware - Structured logging configuration for MCP Tool Server.

This module provides comprehensive logging setup and utilities for the
MCP Tool Server. Implements structured logging with JSON formatting,
performance tracking, and integration with monitoring systems.

Logging Features:
- Structured JSON logging for production environments
- Performance timing and metrics collection
- Request/response logging with sanitization
- Error tracking and debugging information
- Integration with external monitoring systems
"""

import logging
import logging.config
import json
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from contextvars import ContextVar

from config import settings

# Context variables for request tracking
request_id_var: ContextVar[Optional[str]] = ContextVar('request_id', default=None)
agent_id_var: ContextVar[Optional[str]] = ContextVar('agent_id', default=None)


class StructuredFormatter(logging.Formatter):
    """Custom logging formatter for structured JSON output.
    
    Formats log records as structured JSON with consistent field names,
    timestamps, and context information. Includes request tracking and
    performance metrics when available.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON.
        
        :param record: Log record to format
        :type record: logging.LogRecord
        :return: Formatted JSON log entry
        :rtype: str
        """
        # Base log entry structure
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": "mcp-tool-server",
            "environment": settings.ENVIRONMENT
        }
        
        # Add context information if available
        request_id = request_id_var.get()
        if request_id:
            log_entry["request_id"] = request_id
            
        agent_id = agent_id_var.get()
        if agent_id:
            log_entry["agent_id"] = agent_id
        
        # Add exception information if present
        if record.exc_info:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add extra fields from log record
        extra_fields = {}
        for key, value in record.__dict__.items():
            if key not in ['name', 'msg', 'args', 'levelname', 'levelno', 'pathname',
                          'filename', 'module', 'lineno', 'funcName', 'created',
                          'msecs', 'relativeCreated', 'thread', 'threadName',
                          'processName', 'process', 'getMessage', 'exc_info',
                          'exc_text', 'stack_info']:
                extra_fields[key] = value
        
        if extra_fields:
            log_entry["extra"] = extra_fields
        
        return json.dumps(log_entry, default=str)


def setup_logging() -> None:
    """Configure logging for the MCP Tool Server.
    
    Sets up structured logging with appropriate handlers, formatters,
    and log levels based on environment configuration. Configures
    both console and file output when specified.
    """
    
    # Create structured formatter
    structured_formatter = StructuredFormatter()
    
    # Create simple formatter for development
    simple_formatter = logging.Formatter(
        fmt=settings.LOG_FORMAT,
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Choose formatter based on environment
    formatter = structured_formatter if settings.ENVIRONMENT == "production" else simple_formatter
    
    # Configure logging
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "structured": {
                "()": StructuredFormatter,
            },
            "simple": {
                "format": settings.LOG_FORMAT,
                "datefmt": "%Y-%m-%d %H:%M:%S"
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": settings.LOG_LEVEL,
                "formatter": "structured" if settings.ENVIRONMENT == "production" else "simple",
                "stream": "ext://sys.stdout"
            }
        },
        "loggers": {
            "": {  # Root logger
                "level": settings.LOG_LEVEL,
                "handlers": ["console"]
            },
            "uvicorn": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False
            },
            "uvicorn.access": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False
            }
        }
    }
    
    # Add file handler if log file is specified
    if settings.LOG_FILE:
        logging_config["handlers"]["file"] = {
            "class": "logging.handlers.RotatingFileHandler",
            "level": settings.LOG_LEVEL,
            "formatter": "structured",
            "filename": settings.LOG_FILE,
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "encoding": "utf-8"
        }
        
        # Add file handler to all loggers
        for logger_config in logging_config["loggers"].values():
            logger_config["handlers"].append("file")
    
    # Apply logging configuration
    logging.config.dictConfig(logging_config)
    
    # Log configuration completion
    logger = logging.getLogger(__name__)
    logger.info(
        "logging_configured",
        log_level=settings.LOG_LEVEL,
        environment=settings.ENVIRONMENT,
        log_file=settings.LOG_FILE,
        structured=settings.ENVIRONMENT == "production"
    )


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance for the specified module.
    
    Returns a logger instance with proper configuration for structured
    logging and context tracking. Use this instead of logging.getLogger
    for consistent logging behavior.
    
    :param name: Logger name (typically __name__)
    :type name: str
    :return: Configured logger instance
    :rtype: logging.Logger
    """
    return logging.getLogger(name)


class PerformanceTimer:
    """Context manager for timing operations and logging performance metrics.
    
    Provides easy performance timing with automatic logging of execution
    times. Supports both synchronous and asynchronous operations with
    structured logging output.
    
    Usage:
        with PerformanceTimer("operation_name"):
            # Timed operation here
            pass
            
        async with PerformanceTimer("async_operation", async_mode=True):
            # Async timed operation here
            await some_async_function()
    """
    
    def __init__(self, operation_name: str, logger_name: Optional[str] = None, async_mode: bool = False):
        """Initialize performance timer.
        
        :param operation_name: Name of the operation being timed
        :type operation_name: str
        :param logger_name: Optional logger name (defaults to calling module)
        :type logger_name: Optional[str]
        :param async_mode: Whether this is for async operations
        :type async_mode: bool
        """
        self.operation_name = operation_name
        self.logger = get_logger(logger_name or __name__)
        self.start_time: Optional[float] = None
        self.async_mode = async_mode
    
    def __enter__(self):
        """Start timing operation."""
        self.start_time = time.time()
        self.logger.debug(
            "performance_timer_started",
            operation=self.operation_name
        )
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Complete timing and log results."""
        if self.start_time is not None:
            duration_ms = (time.time() - self.start_time) * 1000
            
            if exc_type is None:
                self.logger.info(
                    "performance_timer_completed",
                    operation=self.operation_name,
                    duration_ms=round(duration_ms, 2)
                )
            else:
                self.logger.warning(
                    "performance_timer_failed",
                    operation=self.operation_name,
                    duration_ms=round(duration_ms, 2),
                    error_type=exc_type.__name__ if exc_type else None
                )
    
    async def __aenter__(self):
        """Start timing async operation."""
        if not self.async_mode:
            raise RuntimeError("Use async_mode=True for async operations")
        return self.__enter__()
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Complete timing async operation."""
        return self.__exit__(exc_type, exc_val, exc_tb)


def set_request_context(request_id: str, agent_id: Optional[str] = None) -> None:
    """Set request context for logging correlation.
    
    Sets context variables that will be included in all log entries
    for the current request. Use this to correlate logs across
    different components and operations.
    
    :param request_id: Unique request identifier
    :type request_id: str
    :param agent_id: Optional agent identifier
    :type agent_id: Optional[str]
    """
    request_id_var.set(request_id)
    if agent_id:
        agent_id_var.set(agent_id)


def clear_request_context() -> None:
    """Clear request context variables.
    
    Clears all context variables to prevent context leakage
    between requests. Should be called at the end of request
    processing.
    """
    request_id_var.set(None)
    agent_id_var.set(None)