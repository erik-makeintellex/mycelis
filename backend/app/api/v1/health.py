"""
Health Check Endpoints for MYCELIS Platform.

This module provides a unified import point for the health check system.
The actual implementation is modularized across multiple files for better
maintainability and adherence to the 250-line limit requirement.

Module structure:
- models.py: Pydantic models for health responses
- checks.py: Individual component health check functions
- utils.py: Utility functions for status determination
- endpoints.py: FastAPI route handlers
"""

# Re-export all health check functionality from the modular implementation
from .health.endpoints import router
from .health.models import HealthStatus, ComponentStatus, DetailedHealthResponse
from .health.checks import (
    check_database,
    check_redis,
    check_nats,
    check_ai_models,
    check_leader_election,
)
from .health.utils import determine_overall_status

# Maintain backward compatibility with existing imports
__all__ = [
    "router",
    "HealthStatus",
    "ComponentStatus",
    "DetailedHealthResponse",
    "check_database",
    "check_redis",
    "check_nats",
    "check_ai_models",
    "check_leader_election",
    "determine_overall_status",
]