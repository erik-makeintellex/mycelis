"""
MCP Tool Server Workflow Tests - Entry Point Module.

This module provides backward compatibility by importing all MCP Tool Server
workflow tests from their focused, smaller modules. This maintains existing
test discovery while organizing tests into manageable, focused files.

For direct access to specific test categories, import from:
- test_mcp_server_health: Health checks and error handling tests
- test_mcp_tool_execution: Individual tool execution tests
- test_mcp_performance: Performance and concurrency tests
- test_mcp_integration: End-to-end integration tests
"""

# Import all test classes for backward compatibility
from .test_mcp_server_health import TestMCPServerHealth
from .test_mcp_tool_execution import TestMCPToolExecution
from .test_mcp_performance import TestMCPPerformance
from .test_mcp_integration import TestMCPIntegration
from .test_mcp_agent_runtime import test_agent_runtime_mcp_integration

# Alias for backward compatibility
TestMCPToolServerWorkflow = TestMCPIntegration

__all__ = [
    'TestMCPServerHealth',
    'TestMCPToolExecution',
    'TestMCPPerformance',
    'TestMCPIntegration',
    'TestMCPToolServerWorkflow',  # Backward compatibility alias
    'test_agent_runtime_mcp_integration'
]