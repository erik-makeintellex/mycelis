"""
Health Check Data Models for MYCELIS Platform.

Pydantic models for health check responses and component status reporting.
These models provide structured data formats for health monitoring endpoints.
"""

import time
from typing import Dict, Any, List

from pydantic import BaseModel


class HealthStatus(BaseModel):
    """
    Basic health check status model.

    Used for simple health status responses that provide minimal
    information about service availability and basic metadata.

    :param status: Health status indicator ("healthy", "degraded", "unhealthy")
    :type status: str
    :param timestamp: Unix timestamp when the health check was performed
    :type timestamp: float
    :param service: Name of the service being monitored
    :type service: str
    :param version: Version identifier of the service
    :type version: str
    :param environment: Deployment environment (development, production, etc.)
    :type environment: str
    """
    status: str  # "healthy", "degraded", "unhealthy"
    timestamp: float
    service: str
    version: str
    environment: str


class ComponentStatus(BaseModel):
    """
    Individual component health status model.

    Represents the health status of a single system component such as
    database, Redis, NATS, AI models, or leader election. Includes
    performance metrics and detailed error information when available.

    :param name: Component name identifier
    :type name: str
    :param status: Component health status ("healthy", "degraded", "unhealthy", "unavailable")
    :type status: str
    :param response_time_ms: Response time for the health check in milliseconds
    :type response_time_ms: float
    :param details: Additional component-specific information
    :type details: Dict[str, Any]
    :param error: Error message if the component check failed
    :type error: str
    """
    name: str
    status: str  # "healthy", "degraded", "unhealthy", "unavailable"
    response_time_ms: float
    details: Dict[str, Any] = {}
    error: str = ""


class DetailedHealthResponse(BaseModel):
    """
    Comprehensive health check response model.

    Provides complete system health information including overall status,
    individual component statuses, performance metrics, and summary statistics.
    Used by the readiness probe and detailed health monitoring endpoints.

    :param status: Overall system health status
    :type status: str
    :param timestamp: Unix timestamp when the health check was performed
    :type timestamp: float
    :param service: Name of the service being monitored
    :type service: str
    :param version: Version identifier of the service
    :type version: str
    :param environment: Deployment environment
    :type environment: str
    :param uptime_seconds: Service uptime in seconds since startup
    :type uptime_seconds: float
    :param components: List of individual component health statuses
    :type components: List[ComponentStatus]
    :param summary: Count summary of component statuses by type
    :type summary: Dict[str, int]
    """
    status: str
    timestamp: float
    service: str
    version: str
    environment: str
    uptime_seconds: float
    components: List[ComponentStatus]
    summary: Dict[str, int]


# Track application start time for uptime calculations
_app_start_time = time.time()


def get_app_start_time() -> float:
    """
    Get the application start time for uptime calculations.

    Returns the Unix timestamp when the application was started,
    used for calculating service uptime in health check responses.

    :return: Unix timestamp of application startup
    :rtype: float
    """
    return _app_start_time