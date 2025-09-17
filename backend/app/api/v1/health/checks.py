"""
Health Check Functions for MYCELIS Platform Components.

Individual health check functions for each system component including
database, Redis, NATS, AI models, and leader election. Each function
returns a ComponentStatus with detailed information about component health.
"""

import asyncio
import time
from typing import Dict, Any, List

import redis.asyncio as redis
import nats

from app.core.config import settings
from app.core.database import db_manager
from app.core.logging import get_logger, PerformanceTimer
from app.services.leader_election import leader_election
from .models import ComponentStatus

logger = get_logger(__name__)


async def check_database() -> ComponentStatus:
    """
    Check database connectivity and performance.

    Performs a comprehensive health check of the PostgreSQL database
    including connection verification and basic performance metrics.
    Uses the database manager's built-in health check functionality.

    :return: Database component status with connection details
    :rtype: ComponentStatus
    :raises Exception: If database health check encounters unexpected errors
    """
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
    """
    Check Redis connectivity and performance.

    Establishes a temporary Redis connection and performs basic
    read/write operations to verify functionality. Includes Redis
    server information and performance metrics in the response.

    :return: Redis component status with server information
    :rtype: ComponentStatus
    :raises Exception: If Redis health check encounters connection errors
    """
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
    """
    Check NATS JetStream connectivity and functionality.

    Establishes a connection to NATS and tests JetStream functionality
    by retrieving account information. Provides detailed JetStream
    metrics including streams, consumers, and storage information.

    :return: NATS component status with JetStream metrics
    :rtype: ComponentStatus
    :raises Exception: If NATS health check encounters connection errors
    """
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

    Discovers AI providers and models from the AgentPersona database table
    and tests their health using the centralized AIProviderManager architecture.
    Provides comprehensive status information about configured AI providers
    and their availability.

    :return: AI models component status with provider details
    :rtype: ComponentStatus
    :raises Exception: If AI models health check encounters unexpected errors
    """
    start_time = time.time()

    try:
        async with PerformanceTimer("health_check_ai_models", async_mode=True):
            from app.services.ai_provider import ai_provider_manager
            from app.models.agent import AgentPersona
            from sqlalchemy import select, distinct, func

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
            try:
                async with db_manager.get_session() as session:
                    # Query distinct providers from agent personas
                    result = await session.execute(
                        select(distinct(AgentPersona.default_provider))
                        .where(AgentPersona.is_active == True)
                    )
                    persona_configs = result.fetchall()

                    # Count total active personas using efficient SQL COUNT
                    count_result = await session.execute(
                        select(func.count(AgentPersona.id))
                        .where(AgentPersona.is_active == True)
                    )
                    details["total_personas"] = count_result.scalar()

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
    """
    Check leader election status and connectivity.

    Verifies the health of the leader election service including
    Redis connectivity and election state. Provides detailed
    information about the current election status and configuration.

    :return: Leader election component status with election details
    :rtype: ComponentStatus
    :raises Exception: If leader election health check encounters errors
    """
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