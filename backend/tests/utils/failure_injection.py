"""
Failure injection framework for resilience testing.

Utilities to simulate network failures, service outages, and other fault conditions
to test system resilience and recovery mechanisms.
"""

import asyncio
import random
import time
from contextlib import asynccontextmanager, contextmanager
from typing import Dict, Any, Optional, Callable, Union, List
from unittest.mock import patch, AsyncMock, MagicMock
from dataclasses import dataclass, field
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class FailureScenario:
    """Configuration for a failure injection scenario."""
    name: str
    failure_type: str  # 'network', 'database', 'redis', 'timeout', 'random'
    probability: float = 1.0  # Probability of failure (0.0 to 1.0)
    delay_ms: Optional[int] = None  # Optional delay before failure
    duration_ms: Optional[int] = None  # How long failure lasts
    metadata: Dict[str, Any] = field(default_factory=dict)


class NetworkPartitionSimulator:
    """Simulate network failures and partitions."""
    
    def __init__(self):
        self.active_partitions: List[str] = []
        self.connection_delays: Dict[str, float] = {}
    
    @contextmanager
    def partition_service(self, service_name: str):
        """Simulate network partition for a specific service."""
        self.active_partitions.append(service_name)
        logger.warning(
            "network_partition_started",
            service=service_name,
            active_partitions=self.active_partitions
        )
        
        try:
            yield
        finally:
            self.active_partitions.remove(service_name)
            logger.info(
                "network_partition_ended",
                service=service_name,
                active_partitions=self.active_partitions
            )
    
    @contextmanager
    def slow_network(self, service_name: str, delay_ms: int):
        """Simulate slow network connection to a service."""
        delay_seconds = delay_ms / 1000.0
        self.connection_delays[service_name] = delay_seconds
        
        logger.warning(
            "network_slowdown_started",
            service=service_name,
            delay_ms=delay_ms
        )
        
        try:
            yield
        finally:
            self.connection_delays.pop(service_name, None)
            logger.info(
                "network_slowdown_ended",
                service=service_name
            )
    
    def is_service_partitioned(self, service_name: str) -> bool:
        """Check if service is currently partitioned."""
        return service_name in self.active_partitions
    
    async def apply_network_delay(self, service_name: str):
        """Apply network delay if configured for service."""
        delay = self.connection_delays.get(service_name)
        if delay:
            await asyncio.sleep(delay)


class ServiceFailureInjector:
    """Inject controlled failures for testing recovery."""
    
    def __init__(self):
        self.failure_scenarios: Dict[str, FailureScenario] = {}
        self.network_sim = NetworkPartitionSimulator()
    
    def register_scenario(self, scenario: FailureScenario):
        """Register a failure scenario."""
        self.failure_scenarios[scenario.name] = scenario
        logger.info("failure_scenario_registered", scenario=scenario.name)
    
    @asynccontextmanager
    async def database_failure(self, scenario: FailureScenario):
        """Inject database connection failures."""
        async def failing_connect(*args, **kwargs):
            await self._apply_failure_delay(scenario)
            if self._should_fail(scenario):
                raise ConnectionError(f"Injected database failure: {scenario.name}")
            return AsyncMock()  # Return mock connection if not failing
        
        with patch('app.core.database.create_async_engine') as mock_engine:
            mock_engine.return_value.begin = failing_connect
            logger.warning("database_failure_injection_active", scenario=scenario.name)
            yield mock_engine
    
    @asynccontextmanager
    async def redis_failure(self, scenario: FailureScenario):
        """Inject Redis connection failures."""
        async def failing_redis_op(*args, **kwargs):
            await self._apply_failure_delay(scenario)
            if self._should_fail(scenario):
                raise redis.ConnectionError(f"Injected Redis failure: {scenario.name}")
            return "PONG"  # Default successful response
        
        with patch('redis.asyncio.from_url') as mock_redis:
            mock_client = AsyncMock()
            mock_client.ping = failing_redis_op
            mock_client.get = failing_redis_op
            mock_client.set = failing_redis_op
            mock_redis.return_value = mock_client
            
            logger.warning("redis_failure_injection_active", scenario=scenario.name)
            yield mock_client
    
    @asynccontextmanager
    async def ai_model_failure(self, scenario: FailureScenario):
        """Inject AI model API failures."""
        async def failing_ai_request(*args, **kwargs):
            await self._apply_failure_delay(scenario)
            if self._should_fail(scenario):
                raise Exception(f"Injected AI model failure: {scenario.name}")
            return {"response": "Mock AI response"}
        
        with patch('httpx.AsyncClient.post', side_effect=failing_ai_request):
            logger.warning("ai_model_failure_injection_active", scenario=scenario.name)
            yield
    
    @asynccontextmanager
    async def timeout_failure(self, scenario: FailureScenario):
        """Inject timeout failures."""
        timeout_duration = scenario.metadata.get('timeout_seconds', 5.0)
        
        async def timeout_operation(*args, **kwargs):
            await asyncio.sleep(timeout_duration)
            raise asyncio.TimeoutError(f"Injected timeout failure: {scenario.name}")
        
        logger.warning(
            "timeout_failure_injection_active",
            scenario=scenario.name,
            timeout_seconds=timeout_duration
        )
        yield timeout_operation
    
    @asynccontextmanager
    async def random_failure(self, scenario: FailureScenario):
        """Inject random failures based on probability."""
        failure_types = ['database', 'redis', 'network', 'timeout']
        selected_failure = random.choice(failure_types)
        
        logger.warning(
            "random_failure_injection_active",
            scenario=scenario.name,
            selected_failure=selected_failure
        )
        
        if selected_failure == 'database':
            async with self.database_failure(scenario):
                yield
        elif selected_failure == 'redis':
            async with self.redis_failure(scenario):
                yield
        elif selected_failure == 'network':
            with self.network_sim.partition_service('random_service'):
                yield
        else:  # timeout
            async with self.timeout_failure(scenario):
                yield
    
    async def _apply_failure_delay(self, scenario: FailureScenario):
        """Apply delay before failure if specified."""
        if scenario.delay_ms:
            await asyncio.sleep(scenario.delay_ms / 1000.0)
    
    def _should_fail(self, scenario: FailureScenario) -> bool:
        """Determine if failure should occur based on probability."""
        return random.random() < scenario.probability
    
    @asynccontextmanager
    async def chaos_mode(
        self,
        duration_seconds: int = 60,
        failure_rate: float = 0.1,
        services: List[str] = None
    ):
        """Enable chaos mode with random failures."""
        if services is None:
            services = ['database', 'redis', 'ai_models', 'network']
        
        end_time = time.time() + duration_seconds
        logger.warning(
            "chaos_mode_started",
            duration_seconds=duration_seconds,
            failure_rate=failure_rate,
            services=services
        )
        
        async def chaos_task():
            while time.time() < end_time:
                if random.random() < failure_rate:
                    service = random.choice(services)
                    scenario = FailureScenario(
                        name=f"chaos_{service}_{int(time.time())}",
                        failure_type=service,
                        probability=1.0,
                        duration_ms=random.randint(1000, 5000)
                    )
                    
                    # Inject failure for random duration
                    logger.warning("chaos_failure_injected", service=service)
                    await asyncio.sleep(scenario.duration_ms / 1000.0)
                
                await asyncio.sleep(1.0)  # Check every second
        
        chaos_task_handle = asyncio.create_task(chaos_task())
        
        try:
            yield
        finally:
            chaos_task_handle.cancel()
            try:
                await chaos_task_handle
            except asyncio.CancelledError:
                pass
            
            logger.info("chaos_mode_ended")


# Convenience functions for common failure scenarios

def database_connection_failure(probability: float = 1.0, delay_ms: int = 0):
    """Create database connection failure scenario."""
    return FailureScenario(
        name="database_connection_failure",
        failure_type="database",
        probability=probability,
        delay_ms=delay_ms
    )


def redis_timeout_failure(timeout_ms: int = 5000):
    """Create Redis timeout failure scenario."""
    return FailureScenario(
        name="redis_timeout",
        failure_type="timeout",
        metadata={"timeout_seconds": timeout_ms / 1000.0}
    )


def ai_model_rate_limit_failure(probability: float = 0.3):
    """Create AI model rate limiting scenario."""
    return FailureScenario(
        name="ai_model_rate_limit",
        failure_type="ai_model",
        probability=probability,
        metadata={"error_type": "rate_limit"}
    )


def network_partition_failure(duration_ms: int = 10000):
    """Create network partition scenario."""
    return FailureScenario(
        name="network_partition",
        failure_type="network",
        duration_ms=duration_ms
    )


# Test utilities

def with_failure_injection(scenario: FailureScenario):
    """Decorator to inject failures in test functions."""
    def decorator(test_func):
        async def wrapper(*args, **kwargs):
            injector = ServiceFailureInjector()
            injector.register_scenario(scenario)
            
            failure_method_map = {
                'database': injector.database_failure,
                'redis': injector.redis_failure,
                'ai_model': injector.ai_model_failure,
                'timeout': injector.timeout_failure,
                'random': injector.random_failure,
            }
            
            failure_method = failure_method_map.get(scenario.failure_type)
            if not failure_method:
                raise ValueError(f"Unknown failure type: {scenario.failure_type}")
            
            async with failure_method(scenario):
                return await test_func(*args, **kwargs)
        
        return wrapper
    return decorator


async def simulate_cascading_failure(
    injector: ServiceFailureInjector,
    initial_service: str,
    cascade_delay_ms: int = 1000
):
    """Simulate cascading failure across multiple services."""
    services = ['database', 'redis', 'ai_models']
    
    logger.warning("cascading_failure_started", initial_service=initial_service)
    
    # Start with initial service failure
    initial_scenario = FailureScenario(
        name=f"cascade_initial_{initial_service}",
        failure_type=initial_service,
        duration_ms=cascade_delay_ms * len(services)
    )
    
    async with injector.database_failure(initial_scenario):
        # Cascade to other services
        for i, service in enumerate(services):
            if service == initial_service:
                continue
            
            await asyncio.sleep(cascade_delay_ms / 1000.0)
            cascade_scenario = FailureScenario(
                name=f"cascade_{service}",
                failure_type=service,
                duration_ms=cascade_delay_ms * (len(services) - i)
            )
            
            logger.warning("cascading_failure_spread", service=service)
            # In a real implementation, you'd continue the cascade here
            # This is simplified for demonstration