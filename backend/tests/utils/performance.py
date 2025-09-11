"""
Performance testing utilities for MYCELIS Platform.

Tools for benchmarking AI team orchestration and distributed system performance.
"""

import asyncio
import time
from contextlib import asynccontextmanager
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
import statistics

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class PerformanceMetric:
    """Performance measurement result."""
    operation: str
    duration_ms: float
    success: bool
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class OrchestrationBenchmark:
    """Performance testing for team orchestration workflows."""
    
    def __init__(self):
        self.metrics: List[PerformanceMetric] = []
    
    @asynccontextmanager
    async def measure_operation(self, operation_name: str, **metadata):
        """Context manager to measure operation performance."""
        start_time = time.time()
        error = None
        success = True
        
        try:
            yield
        except Exception as e:
            error = str(e)
            success = False
            raise
        finally:
            duration_ms = (time.time() - start_time) * 1000
            metric = PerformanceMetric(
                operation=operation_name,
                duration_ms=duration_ms,
                success=success,
                error=error,
                metadata=metadata or {}
            )
            self.metrics.append(metric)
            
            logger.info(
                "performance_metric_recorded",
                operation=operation_name,
                duration_ms=duration_ms,
                success=success,
                error=error
            )
    
    async def benchmark_ai_model_request(self, model_call: Callable):
        """Benchmark AI model request performance."""
        async with self.measure_operation("ai_model_request"):
            return await model_call()
    
    async def benchmark_team_deployment(self, team_deploy_call: Callable):
        """Benchmark team deployment performance."""
        async with self.measure_operation("team_deployment"):
            return await team_deploy_call()
    
    async def benchmark_task_execution(self, task_execute_call: Callable):
        """Benchmark task execution performance."""
        async with self.measure_operation("task_execution"):
            return await task_execute_call()
    
    def get_summary_stats(self, operation_filter: Optional[str] = None) -> Dict[str, Any]:
        """Get summary statistics for recorded metrics."""
        filtered_metrics = self.metrics
        if operation_filter:
            filtered_metrics = [m for m in self.metrics if operation_filter in m.operation]
        
        if not filtered_metrics:
            return {"count": 0, "operations": []}
        
        durations = [m.duration_ms for m in filtered_metrics]
        successful_metrics = [m for m in filtered_metrics if m.success]
        
        return {
            "count": len(filtered_metrics),
            "success_rate": len(successful_metrics) / len(filtered_metrics),
            "duration_stats": {
                "min_ms": min(durations),
                "max_ms": max(durations),
                "mean_ms": statistics.mean(durations),
                "median_ms": statistics.median(durations),
                "std_dev_ms": statistics.stdev(durations) if len(durations) > 1 else 0,
            },
            "operations": list(set([m.operation for m in filtered_metrics]))
        }
    
    def assert_performance_requirements(
        self,
        max_duration_ms: float,
        min_success_rate: float = 1.0,
        operation_filter: Optional[str] = None
    ):
        """Assert that performance requirements are met."""
        stats = self.get_summary_stats(operation_filter)
        
        if stats["count"] == 0:
            raise AssertionError("No metrics recorded for performance assertion")
        
        assert stats["success_rate"] >= min_success_rate, (
            f"Success rate {stats['success_rate']:.2%} is below required {min_success_rate:.2%}"
        )
        
        assert stats["duration_stats"]["max_ms"] <= max_duration_ms, (
            f"Max duration {stats['duration_stats']['max_ms']:.2f}ms exceeds limit {max_duration_ms}ms"
        )


class LoadTestingFramework:
    """Load testing utilities for AI Team Engine."""
    
    def __init__(self, max_concurrent: int = 10):
        self.max_concurrent = max_concurrent
        self.results: List[PerformanceMetric] = []
    
    async def run_concurrent_requests(
        self,
        request_func: Callable,
        num_requests: int,
        operation_name: str = "concurrent_request"
    ) -> List[PerformanceMetric]:
        """Run multiple requests concurrently with throttling."""
        semaphore = asyncio.Semaphore(self.max_concurrent)
        
        async def throttled_request():
            async with semaphore:
                start_time = time.time()
                error = None
                success = True
                
                try:
                    await request_func()
                except Exception as e:
                    error = str(e)
                    success = False
                
                duration_ms = (time.time() - start_time) * 1000
                return PerformanceMetric(
                    operation=operation_name,
                    duration_ms=duration_ms,
                    success=success,
                    error=error
                )
        
        # Run all requests concurrently
        tasks = [throttled_request() for _ in range(num_requests)]
        results = await asyncio.gather(*tasks)
        
        self.results.extend(results)
        return results
    
    async def stress_test_endpoint(
        self,
        endpoint_func: Callable,
        duration_seconds: int = 30,
        requests_per_second: int = 10
    ) -> Dict[str, Any]:
        """Run stress test on an endpoint for specified duration."""
        end_time = time.time() + duration_seconds
        interval = 1.0 / requests_per_second
        
        results = []
        
        while time.time() < end_time:
            start_time = time.time()
            error = None
            success = True
            
            try:
                await endpoint_func()
            except Exception as e:
                error = str(e)
                success = False
            
            duration_ms = (time.time() - start_time) * 1000
            results.append(PerformanceMetric(
                operation="stress_test_request",
                duration_ms=duration_ms,
                success=success,
                error=error
            ))
            
            # Wait for next interval
            elapsed = time.time() - start_time
            if elapsed < interval:
                await asyncio.sleep(interval - elapsed)
        
        self.results.extend(results)
        
        # Calculate stress test statistics
        successful_requests = [r for r in results if r.success]
        durations = [r.duration_ms for r in results]
        
        return {
            "total_requests": len(results),
            "successful_requests": len(successful_requests),
            "success_rate": len(successful_requests) / len(results) if results else 0,
            "requests_per_second_achieved": len(results) / duration_seconds,
            "avg_response_time_ms": statistics.mean(durations) if durations else 0,
            "max_response_time_ms": max(durations) if durations else 0,
            "min_response_time_ms": min(durations) if durations else 0,
        }


def assert_response_time(max_ms: float):
    """Decorator to assert maximum response time for test functions."""
    def decorator(test_func):
        if asyncio.iscoroutinefunction(test_func):
            async def async_wrapper(*args, **kwargs):
                start_time = time.time()
                result = await test_func(*args, **kwargs)
                duration_ms = (time.time() - start_time) * 1000
                
                assert duration_ms <= max_ms, (
                    f"Test {test_func.__name__} took {duration_ms:.2f}ms, "
                    f"exceeding limit of {max_ms}ms"
                )
                
                return result
            return async_wrapper
        else:
            def sync_wrapper(*args, **kwargs):
                start_time = time.time()
                result = test_func(*args, **kwargs)
                duration_ms = (time.time() - start_time) * 1000
                
                assert duration_ms <= max_ms, (
                    f"Test {test_func.__name__} took {duration_ms:.2f}ms, "
                    f"exceeding limit of {max_ms}ms"
                )
                
                return result
            return sync_wrapper
    return decorator


def measure_memory_usage():
    """Measure current memory usage for performance testing."""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    
    return {
        "rss_mb": memory_info.rss / 1024 / 1024,  # Resident Set Size in MB
        "vms_mb": memory_info.vms / 1024 / 1024,  # Virtual Memory Size in MB
        "percent": process.memory_percent(),
    }