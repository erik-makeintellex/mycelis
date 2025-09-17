"""
Middleware Package - Security, logging, and request processing middleware.

This package contains middleware components for the MCP Tool Server including
authentication, logging, rate limiting, and request/response processing.
All middleware follows FastAPI patterns and integrates with the service architecture.
"""

from .auth import verify_internal_token
from .logging import setup_logging, get_logger
from .rate_limit import RateLimiter

__all__ = [
    "verify_internal_token",
    "setup_logging", 
    "get_logger",
    "RateLimiter"
]