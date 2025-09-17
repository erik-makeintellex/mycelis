"""
Health Check Utility Functions for MYCELIS Platform.

Common utility functions used by health check endpoints for status
determination and response processing. Provides centralized logic
for evaluating overall system health from component statuses.
"""

from typing import List

from .models import ComponentStatus


def determine_overall_status(components: List[ComponentStatus]) -> str:
    """
    Determine overall system status from component statuses.

    Evaluates the health statuses of all system components and determines
    the overall system health using a hierarchical priority system where
    any unhealthy component causes the overall status to be unhealthy.

    Priority order: unhealthy > degraded > healthy
    - If any component is unhealthy, overall status is unhealthy
    - If no components are unhealthy but some are degraded, overall status is degraded
    - If all components are healthy, overall status is healthy

    :param components: List of component health status objects
    :type components: List[ComponentStatus]
    :return: Overall system health status ("healthy", "degraded", "unhealthy")
    :rtype: str

    Example:
        >>> from app.api.v1.health.models import ComponentStatus
        >>> components = [
        ...     ComponentStatus(name="db", status="healthy", response_time_ms=10.0),
        ...     ComponentStatus(name="redis", status="degraded", response_time_ms=50.0)
        ... ]
        >>> determine_overall_status(components)
        'degraded'
    """
    statuses = [comp.status for comp in components]

    if all(s == "healthy" for s in statuses):
        return "healthy"
    elif any(s == "unhealthy" for s in statuses):
        return "unhealthy"
    else:
        return "degraded"