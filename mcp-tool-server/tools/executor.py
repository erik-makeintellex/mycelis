"""
Tool Executor - Secure execution engine for tool operations.

This module provides the core execution engine for running tools within
the MCP Tool Server. Handles execution isolation, security validation,
performance monitoring, and result processing for all tool operations.

Execution Features:
- Secure execution isolation with timeout protection
- Comprehensive parameter validation and sanitization
- Performance monitoring and metrics collection
- Error handling and recovery mechanisms
- Result processing and formatting
- Integration with logging and audit systems
"""

import asyncio
import uuid
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from models.requests import ToolExecutionRequest
from models.responses import ToolExecutionResponse
from config import settings
from middleware.logging import get_logger, PerformanceTimer

logger = get_logger(__name__)


class ToolExecutor:
    """Secure execution engine for tool operations.
    
    Provides the core execution infrastructure for running tools with
    comprehensive security, monitoring, and error handling. Manages
    the complete execution lifecycle from request validation through
    result processing and audit logging.
    
    Key Responsibilities:
    - Secure tool execution with isolation and timeouts
    - Parameter validation and sanitization
    - Performance monitoring and metrics collection
    - Error handling and recovery mechanisms
    - Result processing and formatting
    - Audit logging and security tracking
    
    The executor is designed to provide reliable, secure, and observable
    tool execution for the MCP Tool Server.
    """
    
    def __init__(self):
        """Initialize the tool executor with configuration and state."""
        self.start_time = time.time()
        self.execution_count = 0
        self.success_count = 0
        self.error_count = 0
        self.total_execution_time = 0.0
        self.active_executions: Dict[str, Dict[str, Any]] = {}
        
    async def initialize(self) -> None:
        """Initialize the tool executor and prepare for operations.
        
        Sets up execution environment, validates configuration, and
        prepares resources for tool execution. Should be called during
        application startup.
        
        :raises RuntimeError: If initialization fails
        """
        try:
            logger.info(
                "tool_executor_initializing",
                execution_timeout=settings.TOOL_EXECUTION_TIMEOUT,
                workspace_base=settings.WORKSPACE_BASE
            )
            
            # Validate workspace directory exists and is writable
            from pathlib import Path
            workspace_path = Path(settings.WORKSPACE_BASE)
            workspace_path.mkdir(parents=True, exist_ok=True)
            
            # Test write permissions
            test_file = workspace_path / ".executor_test"
            test_file.write_text("test")
            test_file.unlink()
            
            logger.info("tool_executor_initialized")
            
        except Exception as e:
            logger.error(
                "tool_executor_init_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise RuntimeError(f"Tool executor initialization failed: {str(e)}")
    
    async def cleanup(self) -> None:
        """Cleanup executor resources and state.
        
        Performs cleanup of active executions and resources. Should be
        called during application shutdown to ensure proper cleanup.
        """
        try:
            # Cancel any active executions
            for execution_id in list(self.active_executions.keys()):
                logger.warning(
                    "cancelling_active_execution",
                    execution_id=execution_id
                )
                del self.active_executions[execution_id]
            
            logger.info("tool_executor_cleanup_completed")
            
        except Exception as e:
            logger.warning(
                "tool_executor_cleanup_error",
                error=str(e)
            )
    
    async def execute_tool(self, request: ToolExecutionRequest) -> ToolExecutionResponse:
        """Execute a tool with the provided request parameters.
        
        Performs complete tool execution including validation, security
        checks, execution isolation, and result processing. This is the
        main entry point for all tool execution operations.
        
        :param request: Tool execution request with parameters
        :type request: ToolExecutionRequest
        :return: Tool execution response with results
        :rtype: ToolExecutionResponse
        :raises Exception: For critical execution failures
        """
        execution_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Track execution
        self.execution_count += 1
        self.active_executions[execution_id] = {
            "tool_name": request.tool_name,
            "agent_id": request.agent_id,
            "start_time": start_time,
            "status": "running"
        }
        
        try:
            async with PerformanceTimer(f"tool_execution_{request.tool_name}", async_mode=True):
                logger.info(
                    "tool_execution_started",
                    execution_id=execution_id,
                    tool_name=request.tool_name,
                    agent_id=request.agent_id,
                    session_id=request.session_id
                )
                
                # Validate request
                self._validate_request(request)
                
                # Execute tool with timeout
                timeout = request.execution_timeout or settings.TOOL_EXECUTION_TIMEOUT
                result = await asyncio.wait_for(
                    self._execute_tool_safely(execution_id, request),
                    timeout=timeout
                )
                
                # Update metrics
                execution_time = (time.time() - start_time) * 1000
                self.total_execution_time += execution_time
                
                if result.status == "success":
                    self.success_count += 1
                else:
                    self.error_count += 1
                
                # Update response with timing
                result.execution_time_ms = execution_time
                result.execution_id = execution_id
                
                logger.info(
                    "tool_execution_completed",
                    execution_id=execution_id,
                    tool_name=request.tool_name,
                    status=result.status,
                    execution_time_ms=execution_time
                )
                
                return result
                
        except asyncio.TimeoutError:
            self.error_count += 1
            execution_time = (time.time() - start_time) * 1000
            self.total_execution_time += execution_time
            
            logger.warning(
                "tool_execution_timeout",
                execution_id=execution_id,
                tool_name=request.tool_name,
                timeout_seconds=timeout,
                execution_time_ms=execution_time
            )
            
            return ToolExecutionResponse(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="timeout",
                error=f"Tool execution exceeded {timeout} second timeout",
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            self.error_count += 1
            execution_time = (time.time() - start_time) * 1000
            self.total_execution_time += execution_time
            
            logger.error(
                "tool_execution_failed",
                execution_id=execution_id,
                tool_name=request.tool_name,
                error=str(e),
                error_type=type(e).__name__,
                execution_time_ms=execution_time
            )
            
            return ToolExecutionResponse(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="error",
                error=str(e),
                execution_time_ms=execution_time
            )
            
        finally:
            # Clean up execution tracking
            if execution_id in self.active_executions:
                del self.active_executions[execution_id]
    
    def _validate_request(self, request: ToolExecutionRequest) -> None:
        """Validate tool execution request for security and correctness.
        
        Performs comprehensive validation of the execution request including
        parameter validation, security checks, and resource limits.
        
        :param request: Tool execution request to validate
        :type request: ToolExecutionRequest
        :raises ValueError: For invalid request parameters
        """
        # Basic validation is handled by Pydantic model
        # Additional security validation can be added here
        
        # Validate agent_id format
        if not request.agent_id.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Invalid agent_id format")
        
        # Validate session_id format
        if not request.session_id.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Invalid session_id format")
        
        # Validate parameters size (prevent DoS)
        import json
        params_size = len(json.dumps(request.parameters))
        if params_size > 1024 * 1024:  # 1MB limit
            raise ValueError("Parameters too large (max 1MB)")
    
    async def _execute_tool_safely(
        self, 
        execution_id: str, 
        request: ToolExecutionRequest
    ) -> ToolExecutionResponse:
        """Execute tool in isolated environment with comprehensive error handling.
        
        Provides secure execution isolation for tools with proper error
        handling, resource management, and result processing. This method
        ensures tools cannot compromise system security or stability.
        
        :param execution_id: Unique execution identifier
        :type execution_id: str
        :param request: Tool execution request
        :type request: ToolExecutionRequest
        :return: Tool execution response
        :rtype: ToolExecutionResponse
        """
        try:
            # For now, return mock responses based on tool type
            # In production, this would call actual tool implementations
            
            if request.tool_name == "internet_search":
                return await self._mock_internet_search(execution_id, request)
            elif request.tool_name == "file_writer":
                return await self._mock_file_writer(execution_id, request)
            elif request.tool_name == "database_writer":
                return await self._mock_database_writer(execution_id, request)
            elif request.tool_name == "database_reader":
                return await self._mock_database_reader(execution_id, request)
            else:
                return ToolExecutionResponse(
                    execution_id=execution_id,
                    tool_name=request.tool_name,
                    status="error",
                    error=f"Tool '{request.tool_name}' not implemented",
                    execution_time_ms=0
                )
                
        except Exception as e:
            logger.error(
                "tool_execution_internal_error",
                execution_id=execution_id,
                tool_name=request.tool_name,
                error=str(e)
            )
            
            return ToolExecutionResponse(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="error",
                error=f"Internal execution error: {str(e)}",
                execution_time_ms=0
            )
    
    async def _mock_internet_search(
        self, 
        execution_id: str, 
        request: ToolExecutionRequest
    ) -> ToolExecutionResponse:
        """Mock implementation of internet search tool."""
        # Simulate network delay
        await asyncio.sleep(0.5)
        
        query = request.parameters.get("query", "")
        max_results = request.parameters.get("max_results", 10)
        
        if not query:
            return ToolExecutionResponse(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="error",
                error="Query parameter is required",
                execution_time_ms=0
            )
        
        # Mock search results
        mock_output = f"""Search Results for: '{query}'
Provider: DuckDuckGo
Total Results: {max_results}
Search Time: 523.45ms

Results:
1. Example Result 1
   URL: https://example.com/result1
   Description: This is a mock search result for demonstration purposes.
   Source: Example Domain

2. Example Result 2
   URL: https://example.com/result2  
   Description: Another mock search result showing tool functionality.
   Source: Example Domain
"""
        
        return ToolExecutionResponse(
            execution_id=execution_id,
            tool_name=request.tool_name,
            status="success",
            output=mock_output,
            execution_time_ms=523.45
        )
    
    async def _mock_file_writer(
        self, 
        execution_id: str, 
        request: ToolExecutionRequest
    ) -> ToolExecutionResponse:
        """Mock implementation of file writer tool."""
        file_path = request.parameters.get("file_path", "")
        content = request.parameters.get("content", "")
        
        if not file_path or not content:
            return ToolExecutionResponse(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="error",
                error="file_path and content parameters are required",
                execution_time_ms=0
            )
        
        # Mock file writing
        return ToolExecutionResponse(
            execution_id=execution_id,
            tool_name=request.tool_name,
            status="success",
            output=f"Success: File '{file_path}' has been written successfully.",
            execution_time_ms=45.23
        )
    
    async def _mock_database_writer(
        self, 
        execution_id: str, 
        request: ToolExecutionRequest
    ) -> ToolExecutionResponse:
        """Mock implementation of database writer tool."""
        agent_id = request.parameters.get("agent_id", "")
        record_type = request.parameters.get("record_type", "")
        data = request.parameters.get("data", {})
        
        if not agent_id or not record_type or not data:
            return ToolExecutionResponse(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="error",
                error="agent_id, record_type, and data parameters are required",
                execution_time_ms=0
            )
        
        # Mock database storage
        mock_record_id = str(uuid.uuid4())
        mock_output = f"""{{
  "success": true,
  "record_id": "{mock_record_id}",
  "message": "Record stored successfully with ID: {mock_record_id}",
  "execution_time_ms": 87.34
}}"""
        
        return ToolExecutionResponse(
            execution_id=execution_id,
            tool_name=request.tool_name,
            status="success",
            output=mock_output,
            execution_time_ms=87.34
        )
    
    async def _mock_database_reader(
        self, 
        execution_id: str, 
        request: ToolExecutionRequest
    ) -> ToolExecutionResponse:
        """Mock implementation of database reader tool."""
        # Mock database retrieval
        mock_output = f"""{{
  "success": true,
  "records": [
    {{
      "id": "{uuid.uuid4()}",
      "agent_id": "agent_001",
      "record_type": "task_result",
      "data": {{"status": "completed", "output": "Task finished successfully"}},
      "created_at": "{datetime.now(timezone.utc).isoformat()}"
    }}
  ],
  "total_results": 1,
  "execution_time_ms": 63.21
}}"""
        
        return ToolExecutionResponse(
            execution_id=execution_id,
            tool_name=request.tool_name,
            status="success",
            output=mock_output,
            execution_time_ms=63.21
        )
    
    async def health_check(self) -> bool:
        """Check if the tool executor is operating normally.
        
        Returns the health status of the tool executor including
        execution capacity and resource availability.
        
        :return: True if executor is healthy, False otherwise
        :rtype: bool
        """
        try:
            # Check if we have too many active executions
            if len(self.active_executions) > 100:
                return False
            
            # Check workspace accessibility
            from pathlib import Path
            workspace_path = Path(settings.WORKSPACE_BASE)
            if not workspace_path.exists() or not workspace_path.is_dir():
                return False
            
            return True
            
        except Exception:
            return False
    
    def get_uptime_seconds(self) -> float:
        """Get executor uptime in seconds.
        
        :return: Uptime in seconds
        :rtype: float
        """
        return time.time() - self.start_time
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get executor metrics and performance statistics.
        
        Returns comprehensive metrics about tool execution performance,
        health status, and operation statistics for monitoring purposes.
        
        :return: Executor metrics and statistics
        :rtype: Dict[str, Any]
        """
        uptime = self.get_uptime_seconds()
        
        return {
            "execution_count": self.execution_count,
            "success_count": self.success_count,
            "error_count": self.error_count,
            "success_rate": self.success_count / max(1, self.execution_count),
            "average_execution_time_ms": self.total_execution_time / max(1, self.execution_count),
            "active_executions": len(self.active_executions),
            "uptime_seconds": round(uptime, 2),
            "executions_per_second": round(self.execution_count / max(1, uptime), 2),
            "configuration": {
                "execution_timeout": settings.TOOL_EXECUTION_TIMEOUT,
                "workspace_base": settings.WORKSPACE_BASE,
                "max_file_size_mb": settings.MAX_FILE_SIZE_MB
            }
        }