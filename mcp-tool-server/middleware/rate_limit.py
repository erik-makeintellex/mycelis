"""
Rate Limiting Middleware - Request rate limiting and quota management.

This module provides rate limiting functionality for the MCP Tool Server
to prevent abuse and ensure fair resource usage. Implements sliding window
rate limiting with per-agent quotas and burst protection.

Rate Limiting Features:
- Per-agent rate limiting with configurable quotas
- Sliding window algorithm for smooth rate control
- Burst protection with configurable burst limits
- Memory-based tracking with automatic cleanup
- Comprehensive metrics and monitoring
- Integration with authentication and logging
"""

import asyncio
import time
from collections import defaultdict, deque
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field

from fastapi import HTTPException, status

from config import settings
from .logging import get_logger

logger = get_logger(__name__)


@dataclass
class RateLimitEntry:
    """Individual rate limit entry tracking request timestamps.
    
    Tracks request timestamps for a specific agent to implement
    sliding window rate limiting with efficient memory usage.
    """
    
    timestamps: deque = field(default_factory=deque)
    last_cleanup: float = field(default_factory=time.time)
    
    def add_request(self, timestamp: float) -> None:
        """Add a new request timestamp."""
        self.timestamps.append(timestamp)
    
    def cleanup_old_requests(self, window_seconds: int) -> None:
        """Remove timestamps outside the rate limit window."""
        cutoff_time = time.time() - window_seconds
        
        while self.timestamps and self.timestamps[0] < cutoff_time:
            self.timestamps.popleft()
        
        self.last_cleanup = time.time()
    
    def get_request_count(self, window_seconds: int) -> int:
        """Get the current request count within the window."""
        self.cleanup_old_requests(window_seconds)
        return len(self.timestamps)


class RateLimiter:
    """Rate limiting service for MCP Tool Server requests.
    
    Implements sliding window rate limiting with per-agent quotas,
    burst protection, and automatic cleanup. Provides comprehensive
    rate limiting for tool execution and API endpoints.
    
    Key Features:
    - Per-agent rate limiting with configurable quotas
    - Sliding window algorithm for smooth rate control
    - Burst protection with separate burst limits
    - Automatic cleanup of old request data
    - Comprehensive metrics and monitoring
    - Memory-efficient tracking with configurable limits
    
    The rate limiter is designed to prevent abuse while allowing
    legitimate usage patterns for agent tool execution.
    """
    
    def __init__(self):
        """Initialize rate limiter with configuration and state tracking."""
        self.rate_limits: Dict[str, RateLimitEntry] = defaultdict(RateLimitEntry)
        self.burst_limits: Dict[str, RateLimitEntry] = defaultdict(RateLimitEntry)
        
        # Configuration from settings
        self.requests_per_minute = settings.RATE_LIMIT_REQUESTS_PER_MINUTE
        self.burst_limit = settings.RATE_LIMIT_BURST
        
        # Tracking and metrics
        self.total_requests = 0
        self.total_blocked = 0
        self.start_time = time.time()
        
        # Cleanup configuration
        self.cleanup_interval = 300  # 5 minutes
        self.last_cleanup = time.time()
        self.max_agents_tracked = 10000  # Prevent memory bloat
        
        # Health status
        self._healthy = True
        
    async def initialize(self) -> None:
        """Initialize the rate limiter and start background tasks.
        
        Sets up background cleanup tasks and validates configuration.
        Should be called during application startup.
        """
        try:
            logger.info(
                "rate_limiter_initializing",
                requests_per_minute=self.requests_per_minute,
                burst_limit=self.burst_limit,
                cleanup_interval=self.cleanup_interval
            )
            
            # Start background cleanup task
            asyncio.create_task(self._cleanup_task())
            
            self._healthy = True
            logger.info("rate_limiter_initialized")
            
        except Exception as e:
            logger.error(
                "rate_limiter_init_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            self._healthy = False
            raise
    
    async def cleanup(self) -> None:
        """Cleanup rate limiter resources.
        
        Performs final cleanup of rate limiting data and stops
        background tasks. Should be called during shutdown.
        """
        try:
            self.rate_limits.clear()
            self.burst_limits.clear()
            logger.info("rate_limiter_cleanup_completed")
        except Exception as e:
            logger.warning(
                "rate_limiter_cleanup_error",
                error=str(e)
            )
    
    async def check_limit(self, agent_id: str) -> None:
        """Check if request is within rate limits for the specified agent.
        
        Validates the request against both per-minute and burst rate limits.
        Raises HTTPException if limits are exceeded. Updates tracking
        counters and performs automatic cleanup when needed.
        
        :param agent_id: Unique identifier of the requesting agent
        :type agent_id: str
        :raises HTTPException: If rate limits are exceeded
        """
        current_time = time.time()
        self.total_requests += 1
        
        try:
            # Perform periodic cleanup
            if current_time - self.last_cleanup > self.cleanup_interval:
                await self._perform_cleanup()
            
            # Check burst limit (1-minute window)
            burst_entry = self.burst_limits[agent_id]
            burst_count = burst_entry.get_request_count(60)  # 1 minute
            
            if burst_count >= self.burst_limit:
                self.total_blocked += 1
                logger.warning(
                    "rate_limit_burst_exceeded",
                    agent_id=agent_id,
                    burst_count=burst_count,
                    burst_limit=self.burst_limit
                )
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Burst rate limit exceeded. Limit: {self.burst_limit} requests per minute.",
                    headers={"Retry-After": "60"}
                )
            
            # Check standard rate limit (1-minute window)
            rate_entry = self.rate_limits[agent_id]
            rate_count = rate_entry.get_request_count(60)  # 1 minute
            
            if rate_count >= self.requests_per_minute:
                self.total_blocked += 1
                logger.warning(
                    "rate_limit_exceeded",
                    agent_id=agent_id,
                    rate_count=rate_count,
                    rate_limit=self.requests_per_minute
                )
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Limit: {self.requests_per_minute} requests per minute.",
                    headers={"Retry-After": "60"}
                )
            
            # Record the request
            rate_entry.add_request(current_time)
            burst_entry.add_request(current_time)
            
            logger.debug(
                "rate_limit_check_passed",
                agent_id=agent_id,
                current_rate=rate_count + 1,
                current_burst=burst_count + 1
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(
                "rate_limit_check_failed",
                agent_id=agent_id,
                error=str(e),
                error_type=type(e).__name__
            )
            # Allow request on internal errors to prevent service disruption
            pass
    
    async def _cleanup_task(self) -> None:
        """Background task for periodic cleanup of rate limit data.
        
        Runs continuously to clean up old rate limit entries and
        prevent memory bloat. Handles errors gracefully to avoid
        service disruption.
        """
        while True:
            try:
                await asyncio.sleep(self.cleanup_interval)
                await self._perform_cleanup()
            except asyncio.CancelledError:
                logger.info("rate_limiter_cleanup_task_cancelled")
                break
            except Exception as e:
                logger.error(
                    "rate_limiter_cleanup_task_error",
                    error=str(e)
                )
                # Continue running despite errors
                await asyncio.sleep(60)  # Wait a minute before retrying
    
    async def _perform_cleanup(self) -> None:
        """Perform cleanup of old rate limit entries.
        
        Removes old request timestamps and limits the number of
        tracked agents to prevent memory bloat. Updates metrics
        and logs cleanup statistics.
        """
        try:
            cleanup_start = time.time()
            
            # Clean up rate limit entries
            agents_cleaned = 0
            for agent_id in list(self.rate_limits.keys()):
                entry = self.rate_limits[agent_id]
                entry.cleanup_old_requests(300)  # Keep 5 minutes of history
                
                # Remove empty entries
                if not entry.timestamps:
                    del self.rate_limits[agent_id]
                    agents_cleaned += 1
            
            # Clean up burst limit entries
            for agent_id in list(self.burst_limits.keys()):
                entry = self.burst_limits[agent_id]
                entry.cleanup_old_requests(120)  # Keep 2 minutes of history
                
                # Remove empty entries
                if not entry.timestamps:
                    del self.burst_limits[agent_id]
            
            # Enforce maximum tracked agents
            if len(self.rate_limits) > self.max_agents_tracked:
                # Remove oldest entries (by last cleanup time)
                sorted_agents = sorted(
                    self.rate_limits.items(),
                    key=lambda x: x[1].last_cleanup
                )
                
                agents_to_remove = len(self.rate_limits) - self.max_agents_tracked
                for agent_id, _ in sorted_agents[:agents_to_remove]:
                    del self.rate_limits[agent_id]
                    if agent_id in self.burst_limits:
                        del self.burst_limits[agent_id]
                    agents_cleaned += 1
            
            cleanup_duration = (time.time() - cleanup_start) * 1000
            self.last_cleanup = time.time()
            
            logger.debug(
                "rate_limiter_cleanup_completed",
                agents_cleaned=agents_cleaned,
                agents_tracked=len(self.rate_limits),
                cleanup_duration_ms=round(cleanup_duration, 2)
            )
            
        except Exception as e:
            logger.error(
                "rate_limiter_cleanup_failed",
                error=str(e),
                error_type=type(e).__name__
            )
    
    def get_agent_status(self, agent_id: str) -> Dict[str, any]:
        """Get current rate limit status for a specific agent.
        
        Returns current usage statistics and remaining quota for
        the specified agent. Used for monitoring and debugging.
        
        :param agent_id: Agent identifier to get status for
        :type agent_id: str
        :return: Agent rate limit status information
        :rtype: Dict[str, any]
        """
        rate_entry = self.rate_limits.get(agent_id)
        burst_entry = self.burst_limits.get(agent_id)
        
        rate_count = rate_entry.get_request_count(60) if rate_entry else 0
        burst_count = burst_entry.get_request_count(60) if burst_entry else 0
        
        return {
            "agent_id": agent_id,
            "current_requests_per_minute": rate_count,
            "current_burst_requests": burst_count,
            "rate_limit": self.requests_per_minute,
            "burst_limit": self.burst_limit,
            "rate_remaining": max(0, self.requests_per_minute - rate_count),
            "burst_remaining": max(0, self.burst_limit - burst_count),
            "rate_limited": rate_count >= self.requests_per_minute,
            "burst_limited": burst_count >= self.burst_limit
        }
    
    def get_metrics(self) -> Dict[str, any]:
        """Get comprehensive rate limiter metrics and statistics.
        
        Returns detailed metrics about rate limiting performance,
        current usage, and system health for monitoring purposes.
        
        :return: Rate limiter metrics and statistics
        :rtype: Dict[str, any]
        """
        uptime_seconds = time.time() - self.start_time
        
        return {
            "total_requests": self.total_requests,
            "total_blocked": self.total_blocked,
            "block_rate": self.total_blocked / max(1, self.total_requests),
            "agents_tracked": len(self.rate_limits),
            "uptime_seconds": round(uptime_seconds, 2),
            "requests_per_second": round(self.total_requests / max(1, uptime_seconds), 2),
            "configuration": {
                "requests_per_minute": self.requests_per_minute,
                "burst_limit": self.burst_limit,
                "cleanup_interval": self.cleanup_interval,
                "max_agents_tracked": self.max_agents_tracked
            },
            "health": {
                "healthy": self._healthy,
                "last_cleanup": self.last_cleanup,
                "cleanup_overdue": time.time() - self.last_cleanup > self.cleanup_interval * 2
            }
        }
    
    def is_healthy(self) -> bool:
        """Check if the rate limiter is operating normally.
        
        Returns the health status of the rate limiter including
        cleanup task status and configuration validation.
        
        :return: True if rate limiter is healthy, False otherwise
        :rtype: bool
        """
        # Check basic health status
        if not self._healthy:
            return False
        
        # Check if cleanup is overdue
        if time.time() - self.last_cleanup > self.cleanup_interval * 2:
            return False
        
        # Check memory usage (basic check)
        if len(self.rate_limits) > self.max_agents_tracked * 1.5:
            return False
        
        return True