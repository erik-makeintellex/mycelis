"""
Health Check API Endpoints for MYCELIS Platform.

FastAPI router containing all health monitoring endpoints including
liveness probes, readiness probes, and component-specific health checks.
Provides comprehensive health monitoring capabilities for Kubernetes
and application monitoring systems.
"""

import asyncio
import time

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.core.logging import get_logger, PerformanceTimer
from .models import DetailedHealthResponse, ComponentStatus, get_app_start_time
from .checks import (
    check_database,
    check_redis,
    check_nats,
    check_ai_models,
    check_leader_election,
)
from .utils import determine_overall_status

logger = get_logger(__name__)

router = APIRouter()


@router.get("/healthz")
async def liveness_probe():
    """
    Kubernetes liveness probe endpoint.

    Returns basic application health status without external dependency checks.
    Used by orchestrators to determine if the application process is running
    and responding to requests. This endpoint should always return quickly
    and not depend on external services.

    :return: Basic health status with service metadata
    :rtype: Dict[str, Any]

    Response format:
        {
            "status": "healthy",
            "timestamp": 1641234567.89,
            "service": "mycelis-backend",
            "version": "1.0.0",
            "environment": "production"
        }
    """
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "service": "mycelis-backend",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }


@router.get("/readyz", response_model=DetailedHealthResponse)
async def readiness_probe():
    """
    Kubernetes readiness probe endpoint.

    Performs comprehensive health checks of all system dependencies including
    database, Redis, NATS, AI models, and leader election. Returns detailed
    status information for each component with performance metrics.

    Used by Kubernetes to determine if the service is ready to receive traffic.
    Returns HTTP 503 if any critical components are unhealthy.

    :return: Detailed health status for all system components
    :rtype: DetailedHealthResponse
    :raises HTTPException: HTTP 503 if overall system status is unhealthy

    Response includes:
        - Overall system health status
        - Individual component statuses with response times
        - Service uptime and metadata
        - Summary statistics of component health
    """
    start_time = time.time()

    async with PerformanceTimer("health_check_readiness", async_mode=True):
        logger.info("health_check_readiness_requested")

        # Run all health checks concurrently
        health_checks = await asyncio.gather(
            check_database(),
            check_redis(),
            check_nats(),
            check_ai_models(),
            check_leader_election(),
            return_exceptions=True
        )

        # Process results
        components = []
        for check_result in health_checks:
            if isinstance(check_result, Exception):
                logger.error(
                    "health_check_component_failed",
                    error=str(check_result),
                    error_type=type(check_result).__name__,
                )
                components.append(ComponentStatus(
                    name="unknown",
                    status="unhealthy",
                    response_time_ms=0,
                    error=str(check_result),
                ))
            else:
                components.append(check_result)

        # Calculate summary
        summary = {
            "healthy": len([c for c in components if c.status == "healthy"]),
            "degraded": len([c for c in components if c.status == "degraded"]),
            "unhealthy": len([c for c in components if c.status == "unhealthy"]),
            "unavailable": len([c for c in components if c.status == "unavailable"]),
        }

        overall_status = determine_overall_status(components)
        uptime = time.time() - get_app_start_time()

        response = DetailedHealthResponse(
            status=overall_status,
            timestamp=time.time(),
            service="mycelis-backend",
            version=settings.VERSION,
            environment=settings.ENVIRONMENT,
            uptime_seconds=round(uptime, 2),
            components=components,
            summary=summary,
        )

        # Log health check results
        logger.info(
            "health_check_readiness_completed",
            overall_status=overall_status,
            response_time_ms=round((time.time() - start_time) * 1000, 2),
            healthy_components=summary["healthy"],
            total_components=len(components),
        )

        # Return appropriate HTTP status
        if overall_status == "unhealthy":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=response.dict(),
            )
        elif overall_status == "degraded":
            # Still return 200 for degraded to allow traffic
            pass

        return response


@router.get("/health/components/{component_name}")
async def component_health(component_name: str):
    """
    Get health status for a specific component.

    Performs a health check for an individual system component and returns
    detailed status information. Useful for targeted monitoring and debugging
    of specific system dependencies.

    :param component_name: Name of the component to check (database, redis, nats, ai_models, leader_election)
    :type component_name: str
    :return: Component health status with detailed information
    :rtype: ComponentStatus
    :raises HTTPException: HTTP 404 if component not found, HTTP 503 if component unhealthy

    Available components:
        - database: PostgreSQL database connectivity
        - redis: Redis cache and session store
        - nats: NATS messaging and JetStream
        - ai_models: AI provider availability and models
        - leader_election: Leader election service status
    """
    logger.debug("health_check_component_requested", component=component_name)

    # Map component names to check functions
    check_functions = {
        "database": check_database,
        "redis": check_redis,
        "nats": check_nats,
        "ai_models": check_ai_models,
        "leader_election": check_leader_election,
    }

    if component_name not in check_functions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Component '{component_name}' not found",
        )

    try:
        result = await check_functions[component_name]()

        # Return appropriate status code
        if result.status == "unhealthy":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=result.dict(),
            )

        return result

    except Exception as e:
        logger.error(
            "health_check_component_error",
            component=component_name,
            error=str(e),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Health check failed for {component_name}: {str(e)}",
        )


@router.get("/health/components")
async def health_components():
    """
    Get health status for all components.

    Provides the same comprehensive health data as the /readyz endpoint but
    at a path expected by frontend applications. Returns detailed status
    information for each component in a simplified format optimized for
    dashboard and monitoring UI consumption.

    :return: Simplified health status for all components
    :rtype: Dict[str, Any]
    :raises HTTPException: HTTP 503 if overall system status is unhealthy

    Response format:
        {
            "status": "healthy",
            "components": [
                {
                    "name": "database",
                    "status": "healthy",
                    "response_time_ms": 12.34,
                    "details": {...},
                    "error": ""
                }
            ],
            "summary": {
                "healthy": 5,
                "degraded": 0,
                "unhealthy": 0,
                "unavailable": 0
            },
            "timestamp": 1641234567.89
        }
    """
    logger.debug("health_components_requested")

    try:
        # Use the existing readiness probe logic
        readiness_result = await readiness_probe()

        # Return just the components array in a simplified format
        return {
            "status": readiness_result.status,
            "components": [comp.dict() for comp in readiness_result.components],
            "summary": readiness_result.summary,
            "timestamp": readiness_result.timestamp,
        }

    except HTTPException as he:
        # Re-raise HTTP exceptions (like 503 for unhealthy)
        raise he
    except Exception as e:
        logger.error(
            "health_components_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Health components check failed: {str(e)}",
        )