#!/usr/bin/env python3
"""
Basic test script for MCP Tool Server functionality.

This script validates that the MCP Tool Server can start successfully
and respond to basic health check requests. Used for development
validation and CI/CD pipeline testing.
"""

import asyncio
import subprocess
import time
import signal
import sys
from pathlib import Path

async def test_basic_service():
    """Test basic MCP Tool Server functionality."""
    print("🔧 Testing MCP Tool Server Basic Functionality")
    print("=" * 50)
    
    # Check if we can import the main modules
    try:
        print("📦 Testing module imports...")
        import config
        from models.requests import ToolExecutionRequest, HealthCheckResponse
        from models.responses import ToolExecutionResponse
        from middleware.auth import verify_internal_token
        from middleware.logging import setup_logging, get_logger
        from middleware.rate_limit import RateLimiter
        from tools.registry import ToolRegistry
        from tools.executor import ToolExecutor
        print("✅ All modules imported successfully")
    except ImportError as e:
        print(f"❌ Module import failed: {e}")
        return False
    
    # Test configuration loading
    try:
        print("\n⚙️  Testing configuration...")
        print(f"   Host: {config.settings.HOST}")
        print(f"   Port: {config.settings.PORT}")
        print(f"   Environment: {config.settings.ENVIRONMENT}")
        print(f"   Workspace: {config.settings.WORKSPACE_BASE}")
        print("✅ Configuration loaded successfully")
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False
    
    # Test tool registry initialization
    try:
        print("\n🔧 Testing tool registry...")
        registry = ToolRegistry()
        await registry.initialize()
        
        available_tools = registry.get_available_tools()
        print(f"   Available tools: {available_tools}")
        print(f"   Registry healthy: {registry.is_healthy()}")
        print("✅ Tool registry initialized successfully")
    except Exception as e:
        print(f"❌ Tool registry test failed: {e}")
        return False
    
    # Test tool executor initialization
    try:
        print("\n⚡ Testing tool executor...")
        executor = ToolExecutor()
        await executor.initialize()
        
        health = await executor.health_check()
        metrics = await executor.get_metrics()
        print(f"   Executor healthy: {health}")
        print(f"   Uptime: {executor.get_uptime_seconds():.2f}s")
        print("✅ Tool executor initialized successfully")
        
        await executor.cleanup()
    except Exception as e:
        print(f"❌ Tool executor test failed: {e}")
        return False
    
    # Test rate limiter
    try:
        print("\n🚦 Testing rate limiter...")
        rate_limiter = RateLimiter()
        await rate_limiter.initialize()
        
        # Test rate limit check
        await rate_limiter.check_limit("test_agent")
        print(f"   Rate limiter healthy: {rate_limiter.is_healthy()}")
        print("✅ Rate limiter initialized successfully")
        
        await rate_limiter.cleanup()
    except Exception as e:
        print(f"❌ Rate limiter test failed: {e}")
        return False
    
    # Test request/response models
    try:
        print("\n📝 Testing request/response models...")
        
        # Test tool execution request
        request = ToolExecutionRequest(
            agent_id="test_agent",
            session_id="test_session",
            tool_name="internet_search",
            parameters={"query": "test query"}
        )
        print(f"   Request created: {request.tool_name}")
        
        # Test health check response
        health_response = HealthCheckResponse(
            status="healthy",
            service="mcp-tool-server",
            version="1.0.0",
            environment="test",
            available_tools=4,
            uptime_seconds=0.0
        )
        print(f"   Health response: {health_response.status}")
        print("✅ Request/response models working")
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False
    
    print("\n🎉 All basic tests passed!")
    print("✅ MCP Tool Server is ready for deployment")
    return True

async def test_mock_execution():
    """Test mock tool execution."""
    print("\n🔨 Testing mock tool execution...")
    
    try:
        executor = ToolExecutor()
        await executor.initialize()
        
        # Test internet search mock
        search_request = ToolExecutionRequest(
            agent_id="test_agent",
            session_id="test_session", 
            tool_name="internet_search",
            parameters={"query": "Python programming", "max_results": 5}
        )
        
        search_result = await executor.execute_tool(search_request)
        print(f"   Search execution: {search_result.status}")
        print(f"   Search time: {search_result.execution_time_ms}ms")
        
        # Test file writer mock
        file_request = ToolExecutionRequest(
            agent_id="test_agent",
            session_id="test_session",
            tool_name="file_writer", 
            parameters={"file_path": "test.txt", "content": "Hello World"}
        )
        
        file_result = await executor.execute_tool(file_request)
        print(f"   File write execution: {file_result.status}")
        print(f"   File write time: {file_result.execution_time_ms}ms")
        
        await executor.cleanup()
        print("✅ Mock executions completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Mock execution test failed: {e}")
        return False

if __name__ == "__main__":
    async def main():
        """Main test execution."""
        success = True
        
        # Run basic service tests
        if not await test_basic_service():
            success = False
        
        # Run mock execution tests
        if not await test_mock_execution():
            success = False
        
        if success:
            print("\n🚀 MCP Tool Server - All Tests Passed!")
            print("The service is ready for integration testing.")
            sys.exit(0)
        else:
            print("\n💥 Some tests failed!")
            print("Please check the errors above before proceeding.")
            sys.exit(1)
    
    # Run the tests
    asyncio.run(main())