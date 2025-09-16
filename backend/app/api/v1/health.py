"""
Health Check Endpoints for MYCELIS Platform.

Comprehensive health checks for all system components including database,
Redis, NATS, AI models, and leader election status.
"""

import asyncio
import time
from typing import Dict, Any, List

import redis.asyncio as redis
import nats
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.core.config import settings
from app.core.database import db_manager
from app.core.logging import get_logger, PerformanceTimer
from app.services.leader_election import leader_election

logger = get_logger(__name__)

router = APIRouter()


class HealthStatus(BaseModel):
    """Health check status model."""
    status: str  # "healthy", "degraded", "unhealthy"
    timestamp: float
    service: str
    version: str
    environment: str


class ComponentStatus(BaseModel):
    """Individual component status model."""
    name: str
    status: str  # "healthy", "degraded", "unhealthy", "unavailable"
    response_time_ms: float
    details: Dict[str, Any] = {}
    error: str = ""


class DetailedHealthResponse(BaseModel):
    """Detailed health check response model."""
    status: str
    timestamp: float
    service: str
    version: str
    environment: str
    uptime_seconds: float
    components: List[ComponentStatus]
    summary: Dict[str, int]


# Track application start time
_app_start_time = time.time()


async def check_database() -> ComponentStatus:
    """Check database connectivity and performance."""
    start_time = time.time()
    
    try:
        async with PerformanceTimer("health_check_database", async_mode=True):
            is_healthy = await db_manager.health_check(timeout=settings.HEALTH_CHECK_TIMEOUT)
            
            if is_healthy:
                connection_info = await db_manager.get_connection_info()
                return ComponentStatus(
                    name="database",
                    status="healthy",
                    response_time_ms=round((time.time() - start_time) * 1000, 2),
                    details=connection_info,
                )
            else:
                return ComponentStatus(
                    name="database",
                    status="unhealthy",
                    response_time_ms=round((time.time() - start_time) * 1000, 2),
                    error="Database health check failed",
                )
    
    except Exception as e:
        logger.warning(
            "health_check_database_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        return ComponentStatus(
            name="database",
            status="unhealthy",
            response_time_ms=round((time.time() - start_time) * 1000, 2),
            error=str(e),
        )


async def check_redis() -> ComponentStatus:
    """Check Redis connectivity and performance."""
    start_time = time.time()
    
    try:
        async with PerformanceTimer("health_check_redis", async_mode=True):
            # Create temporary Redis client
            redis_client = redis.from_url(
                settings.REDIS_URL,
                socket_timeout=settings.HEALTH_CHECK_TIMEOUT,
                socket_connect_timeout=settings.HEALTH_CHECK_TIMEOUT,
                decode_responses=True,
            )
            
            # Test basic operations
            await redis_client.ping()
            test_key = "health_check_test"
            await redis_client.set(test_key, "test_value", ex=60)
            value = await redis_client.get(test_key)
            await redis_client.delete(test_key)
            
            # Get Redis info
            info = await redis_client.info()
            await redis_client.close()
            
            if value == "test_value":
                return ComponentStatus(
                    name="redis",
                    status="healthy",
                    response_time_ms=round((time.time() - start_time) * 1000, 2),
                    details={
                        "version": info.get("redis_version", "unknown"),
                        "connected_clients": info.get("connected_clients", 0),
                        "used_memory_human": info.get("used_memory_human", "unknown"),
                        "uptime_in_days": info.get("uptime_in_days", 0),
                    },
                )
            else:
                return ComponentStatus(
                    name="redis",
                    status="degraded",
                    response_time_ms=round((time.time() - start_time) * 1000, 2),
                    error="Redis read/write test failed",
                )
    
    except Exception as e:
        logger.warning(
            "health_check_redis_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        return ComponentStatus(
            name="redis",
            status="unhealthy",
            response_time_ms=round((time.time() - start_time) * 1000, 2),
            error=str(e),
        )


async def check_nats() -> ComponentStatus:
    """Check NATS JetStream connectivity."""
    start_time = time.time()
    
    try:
        async with PerformanceTimer("health_check_nats", async_mode=True):
            # Connect to NATS with timeout
            nc = await asyncio.wait_for(
                nats.connect(
                    settings.NATS_URL,
                    max_reconnect_attempts=1,
                    reconnect_time_wait=1,
                ),
                timeout=settings.HEALTH_CHECK_TIMEOUT
            )
            
            # Test JetStream functionality
            js = nc.jetstream()
            
            # Try to get account info (basic JetStream operation)
            account_info = await js.account_info()
            
            await nc.close()
            
            return ComponentStatus(
                name="nats",
                status="healthy",
                response_time_ms=round((time.time() - start_time) * 1000, 2),
                details={
                    "streams": account_info.streams,
                    "consumers": account_info.consumers,
                    "memory": account_info.memory,
                    "storage": account_info.storage,
                },
            )
    
    except Exception as e:
        logger.warning(
            "health_check_nats_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        return ComponentStatus(
            name="nats",
            status="unhealthy",
            response_time_ms=round((time.time() - start_time) * 1000, 2),
            error=str(e),
        )


async def check_ai_models() -> ComponentStatus:
    """
    Dynamic AI model health check using database configuration and AIProviderManager.

    This function discovers AI providers and models from the AgentPersona database table
    and tests their health using the centralized AIProviderManager architecture.
    """
    start_time = time.time()

    try:
        async with PerformanceTimer("health_check_ai_models", async_mode=True):
            from app.services.ai_provider import ai_provider_manager
            from app.models.agent import AgentPersona
            from app.core.database import get_session
            from sqlalchemy import select, distinct

            details = {
                "ai_mode": settings.AI_MODE,
                "air_gapped": settings.AIR_GAPPED,
                "providers_configured": [],
                "providers_healthy": [],
                "providers_unhealthy": [],
                "models_available": [],
                "models_unavailable": [],
                "total_personas": 0,
            }

            # Discover configured providers from database
            async for session in get_session():
                try:
                    # Query distinct providers from agent personas
                    result = await session.execute(
                        select(distinct(AgentPersona.default_provider))
                        .where(AgentPersona.is_active == True)
                    )
                    persona_configs = result.fetchall()

                    # Count total active personas
                    count_result = await session.execute(
                        select(AgentPersona).where(AgentPersona.is_active == True)
                    )
                    details["total_personas"] = len(count_result.fetchall())

                    # Extract unique providers
                    configured_providers = set()
                    for (provider,) in persona_configs:
                        if provider:
                            configured_providers.add(provider)

                    details["providers_configured"] = list(configured_providers)

                    # Test each configured provider using AIProviderManager
                    if not settings.AIR_GAPPED and configured_providers:
                        for provider in configured_providers:
                            try:
                                # Test provider connection
                                is_healthy = await ai_provider_manager.test_provider_connection(provider)

                                if is_healthy:
                                    details["providers_healthy"].append(provider)

                                    # Get available models for healthy providers
                                    available_models = await ai_provider_manager.get_available_models(provider)
                                    for model in available_models:
                                        details["models_available"].append(f"{provider}:{model}")

                                else:
                                    details["providers_unhealthy"].append(provider)
                                    details["models_unavailable"].append(provider)

                            except Exception as e:
                                logger.warning(
                                    "provider_health_check_failed",
                                    provider=provider,
                                    error=str(e)
                                )
                                details["providers_unhealthy"].append(provider)
                                details["models_unavailable"].append(provider)

                    break  # Exit session loop after first successful session

                except Exception as e:
                    logger.warning("database_query_failed", error=str(e))
                    # Continue to status determination with empty configuration

            # Determine overall AI status based on configured providers
            if settings.AIR_GAPPED:
                status = "healthy"
                details["status_note"] = "Air-gapped mode - external AI providers disabled"

            elif not details["providers_configured"]:
                if settings.ENVIRONMENT in ("development", "test"):
                    status = "healthy"
                    details["status_note"] = "No AI providers configured - optional in development"
                else:
                    status = "unavailable"
                    details["status_note"] = "No AI providers configured in agent personas"

            elif details["providers_healthy"] and not details["providers_unhealthy"]:
                # All configured providers are healthy
                status = "healthy"
                healthy_count = len(details["providers_healthy"])
                model_count = len(details["models_available"])
                details["status_note"] = f"All {healthy_count} configured providers healthy, {model_count} models available"

            elif details["providers_healthy"] and details["providers_unhealthy"]:
                # Mixed state: some providers working, some not
                status = "degraded"
                healthy_count = len(details["providers_healthy"])
                unhealthy_count = len(details["providers_unhealthy"])
                details["status_note"] = f"Mixed provider health: {healthy_count} healthy, {unhealthy_count} unhealthy"

            elif details["providers_unhealthy"] and not details["providers_healthy"]:
                # All configured providers are unhealthy
                if settings.ENVIRONMENT in ("development", "test"):
                    status = "degraded"
                    details["status_note"] = "Configured AI providers not responding - optional in development"
                else:
                    status = "unhealthy"
                    details["status_note"] = f"All {len(details['providers_unhealthy'])} configured providers are unhealthy"

            else:
                # Fallback case
                status = "unavailable"
                details["status_note"] = "Unable to determine AI provider status"

            return ComponentStatus(
                name="AI Models",
                status=status,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
                details=details,
            )

    except Exception as e:
        logger.warning(
            "health_check_ai_models_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        return ComponentStatus(
            name="AI Models",
            status="unhealthy",
            response_time_ms=round((time.time() - start_time) * 1000, 2),
            error=str(e),
        )


async def check_leader_election() -> ComponentStatus:
    """Check leader election status."""
    start_time = time.time()
    
    try:
        async with PerformanceTimer("health_check_leader_election", async_mode=True):
            health_info = await leader_election.health_check()
            
            # Determine status based on election state
            if health_info["running"] and health_info["redis_connected"]:
                status = "healthy"
            elif health_info["running"]:
                status = "degraded"
            else:
                status = "unhealthy"
            
            return ComponentStatus(
                name="leader_election",
                status=status,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
                details=health_info,
            )
    
    except Exception as e:
        logger.warning(
            "health_check_leader_election_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        return ComponentStatus(
            name="leader_election",
            status="unhealthy",
            response_time_ms=round((time.time() - start_time) * 1000, 2),
            error=str(e),
        )


def determine_overall_status(components: List[ComponentStatus]) -> str:
    """Determine overall system status from component statuses."""
    statuses = [comp.status for comp in components]
    
    if all(s == "healthy" for s in statuses):
        return "healthy"
    elif any(s == "unhealthy" for s in statuses):
        return "unhealthy"
    else:
        return "degraded"


@router.get("/healthz")
async def liveness_probe():
    """
    Kubernetes liveness probe endpoint.
    
    Returns basic application health status without external dependency checks.
    Used by orchestrators to determine if the application process is running.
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
    
    Performs comprehensive health checks of all system dependencies.
    Returns detailed status information for each component.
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
        uptime = time.time() - _app_start_time
        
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
    
    Args:
        component_name: Name of the component to check
    
    Returns:
        Component health status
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

    This endpoint provides the same data as /readyz but at the path expected by the frontend.
    Returns detailed status information for each component in a simplified format.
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