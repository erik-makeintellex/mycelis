"""
Structured Logging Framework for MYCELIS Platform.

JSON-based logging with correlation IDs, request tracking, and performance metrics.
Designed for production observability and debugging.
"""

import asyncio
import logging.config
import sys
import time
import uuid
from contextvars import ContextVar
from typing import Any, Dict, Optional, Union

import structlog
from fastapi import Request, Response
from fastapi.routing import APIRoute
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings

# Context variable for correlation ID tracking
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")

# Custom processors for structured logging
def add_correlation_id(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add correlation ID to log records."""
    correlation_id = correlation_id_var.get("")
    if correlation_id:
        event_dict["correlation_id"] = correlation_id
    return event_dict


def add_timestamp(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add ISO timestamp to log records."""
    event_dict["timestamp"] = structlog.stdlib.get_logger().extra.get("timestamp", time.time())
    return event_dict


def add_service_context(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Add service-level context to log records."""
    event_dict.update({
        "service": "mycelis-backend",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    })
    return event_dict


def add_log_level(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure log level is included."""
    if "level" not in event_dict:
        event_dict["level"] = method_name.upper()
    return event_dict


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Middleware to generate and track correlation IDs across requests."""
    
    async def dispatch(self, request: Request, call_next: Any) -> Response:
        """Process request with correlation ID."""
        # Extract or generate correlation ID
        correlation_id = request.headers.get("x-correlation-id") or str(uuid.uuid4())
        correlation_id_var.set(correlation_id)
        
        # Track request start time
        start_time = time.time()
        
        # Log request start
        logger = structlog.get_logger()
        await logger.ainfo(
            "request_started",
            method=request.method,
            url=str(request.url),
            headers=dict(request.headers),
            correlation_id=correlation_id,
        )
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate request duration
            duration = time.time() - start_time
            
            # Log successful response
            await logger.ainfo(
                "request_completed",
                method=request.method,
                url=str(request.url),
                status_code=response.status_code,
                duration_ms=round(duration * 1000, 2),
                correlation_id=correlation_id,
            )
            
            # Add correlation ID to response headers
            response.headers["x-correlation-id"] = correlation_id
            
            return response
            
        except Exception as exc:
            # Calculate request duration even for errors
            duration = time.time() - start_time
            
            # Log error response
            await logger.aerror(
                "request_failed",
                method=request.method,
                url=str(request.url),
                error=str(exc),
                error_type=type(exc).__name__,
                duration_ms=round(duration * 1000, 2),
                correlation_id=correlation_id,
            )
            
            raise


class RequestLoggingRoute(APIRoute):
    """Custom route class for detailed request/response logging."""
    
    def get_route_handler(self) -> Any:
        """Override route handler to add logging."""
        original_route_handler = super().get_route_handler()
        
        async def custom_route_handler(request: Request) -> Any:
            """Custom handler with detailed logging."""
            logger = structlog.get_logger()
            correlation_id = correlation_id_var.get("")
            
            # Log route execution start
            await logger.adebug(
                "route_handler_started",
                route_path=self.path,
                route_name=self.name,
                method=request.method,
                correlation_id=correlation_id,
            )
            
            start_time = time.time()
            
            try:
                # Execute original route handler
                response = await original_route_handler(request)
                
                # Calculate execution time
                execution_time = time.time() - start_time
                
                # Log successful execution
                await logger.adebug(
                    "route_handler_completed",
                    route_path=self.path,
                    route_name=self.name,
                    execution_time_ms=round(execution_time * 1000, 2),
                    correlation_id=correlation_id,
                )
                
                return response
                
            except Exception as exc:
                # Calculate execution time even for errors
                execution_time = time.time() - start_time
                
                # Log error
                await logger.aerror(
                    "route_handler_failed",
                    route_path=self.path,
                    route_name=self.name,
                    error=str(exc),
                    error_type=type(exc).__name__,
                    execution_time_ms=round(execution_time * 1000, 2),
                    correlation_id=correlation_id,
                )
                
                raise
        
        return custom_route_handler


def configure_logging() -> None:
    """Configure structured logging for the application."""
    
    # Configure processors based on log format
    processors = [
        add_service_context,
        add_correlation_id,
        add_log_level,
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="ISO"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    
    if settings.LOG_FORMAT == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer(colors=True))
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                "format": "%(asctime)s %(name)s %(levelname)s %(message)s",
            },
            "text": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": settings.LOG_FORMAT,
                "level": settings.LOG_LEVEL,
                "stream": sys.stdout,
            },
        },
        "root": {
            "level": settings.LOG_LEVEL,
            "handlers": ["console"],
        },
        "loggers": {
            "mycelis": {
                "level": settings.LOG_LEVEL,
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
            "uvicorn.access": {
                "level": "WARNING",  # Reduce noise since we have custom request logging
                "handlers": ["console"],
                "propagate": False,
            },
            "sqlalchemy.engine": {
                "level": "WARNING",
                "handlers": ["console"],
                "propagate": False,
            },
            "sqlalchemy.pool": {
                "level": "WARNING",
                "handlers": ["console"],
                "propagate": False,
            },
            "redis": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
            "nats": {
                "level": "INFO",
                "handlers": ["console"],
                "propagate": False,
            },
        },
    })


def get_logger(name: Optional[str] = None) -> Any:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name, defaults to calling module
    
    Returns:
        Configured structlog logger
    """
    return structlog.get_logger(name)


def log_performance_metric(
    operation: str,
    duration_ms: float,
    metadata: Optional[Dict[str, Any]] = None
) -> None:
    """
    Log a performance metric.
    
    Args:
        operation: Name of the operation being measured
        duration_ms: Duration in milliseconds
        metadata: Additional metadata to include
    """
    logger = get_logger()
    correlation_id = correlation_id_var.get("")
    
    log_data = {
        "event_type": "performance_metric",
        "operation": operation,
        "duration_ms": round(duration_ms, 2),
        "correlation_id": correlation_id,
    }
    
    if metadata:
        log_data.update(metadata)
    
    logger.info("performance_metric", **log_data)


async def log_async_performance_metric(
    operation: str,
    duration_ms: float,
    metadata: Optional[Dict[str, Any]] = None
) -> None:
    """
    Async version of performance metric logging.
    
    Args:
        operation: Name of the operation being measured
        duration_ms: Duration in milliseconds
        metadata: Additional metadata to include
    """
    logger = get_logger()
    correlation_id = correlation_id_var.get("")
    
    log_data = {
        "event_type": "performance_metric",
        "operation": operation,
        "duration_ms": round(duration_ms, 2),
        "correlation_id": correlation_id,
    }
    
    if metadata:
        log_data.update(metadata)
    
    await logger.ainfo("performance_metric", **log_data)


class PerformanceTimer:
    """Context manager for timing operations and logging performance metrics."""
    
    def __init__(self, operation: str, metadata: Optional[Dict[str, Any]] = None, async_mode: bool = False):
        self.operation = operation
        self.metadata = metadata or {}
        self.async_mode = async_mode
        self.start_time: Optional[float] = None
    
    def __enter__(self) -> "PerformanceTimer":
        """Start timing."""
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """End timing and log metric."""
        if self.start_time is not None:
            duration_ms = (time.time() - self.start_time) * 1000
            
            # Add exception info if an error occurred
            if exc_type:
                self.metadata["error"] = True
                self.metadata["error_type"] = exc_type.__name__
                self.metadata["error_message"] = str(exc_val) if exc_val else ""
            
            log_performance_metric(self.operation, duration_ms, self.metadata)
    
    async def __aenter__(self) -> "PerformanceTimer":
        """Async start timing."""
        self.start_time = time.time()
        return self
    
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async end timing and log metric."""
        if self.start_time is not None:
            duration_ms = (time.time() - self.start_time) * 1000
            
            # Add exception info if an error occurred
            if exc_type:
                self.metadata["error"] = True
                self.metadata["error_type"] = exc_type.__name__
                self.metadata["error_message"] = str(exc_val) if exc_val else ""
            
            await log_async_performance_metric(self.operation, duration_ms, self.metadata)