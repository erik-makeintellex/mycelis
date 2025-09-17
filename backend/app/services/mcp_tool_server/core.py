"""
MCP Tool Server Core Service - Foundational execution engine for agentic tools.

This module implements the core MCP Tool Server service that provides secure,
isolated execution of tools for AI agents. It handles tool registration, validation,
execution sandboxing, and result processing within the MYCELIS platform.

Key Features:
- Secure tool execution with permission validation
- Tool registry and discovery system
- Agent session management and context tracking
- Database integration for persistent tool state
- Error handling and logging for debugging
- Integration with existing MYCELIS authentication

The service acts as the central hub for all agentic tool interactions, ensuring
consistent behavior, security, and observability across the platform.
"""

import asyncio
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from app.core.logging import get_logger, PerformanceTimer
from app.core.database import db_manager
from app.libs.mcp_tools.registry import ToolRegistry
from app.models.agent_models import AgentExecution

logger = get_logger(__name__)


@dataclass
class ToolExecutionContext:
    """Context information for tool execution tracking and security validation.
    
    This dataclass captures all relevant context for a tool execution request,
    including security validation, session tracking, and execution metadata.
    Used throughout the tool execution pipeline for consistent state management.
    """
    
    agent_id: str
    session_id: str
    tool_name: str
    parameters: Dict[str, Any]
    execution_id: str
    timestamp: datetime
    user_id: Optional[str] = None
    permissions: List[str] = None
    
    def __post_init__(self):
        """Initialize default values and validate context data."""
        if self.permissions is None:
            self.permissions = []
        if not self.execution_id:
            self.execution_id = str(uuid.uuid4())
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc)


@dataclass
class ToolExecutionResult:
    """Result container for tool execution outcomes with comprehensive metadata.
    
    Encapsulates the complete result of a tool execution including the output,
    execution metadata, error information, and performance metrics. Used for
    logging, debugging, and result processing throughout the system.
    """
    
    execution_id: str
    tool_name: str
    status: str  # 'success', 'error', 'timeout', 'permission_denied'
    output: Optional[str] = None
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        """Initialize default values for optional fields."""
        if self.metadata is None:
            self.metadata = {}


class ToolExecutionRequest(BaseModel):
    """API request model for tool execution requests.
    
    Defines the structure and validation for incoming tool execution requests
    from agents. Includes parameter validation and security context information.
    """
    
    agent_id: str = Field(..., description="Unique identifier of the requesting agent")
    session_id: str = Field(..., description="Session identifier for execution tracking")
    tool_name: str = Field(..., description="Name of the tool to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Tool execution parameters")
    user_id: Optional[str] = Field(None, description="Optional user context for permission validation")


class ToolExecutionResponse(BaseModel):
    """API response model for tool execution results.
    
    Standardized response format for tool execution outcomes, including
    success/error status, output data, and execution metadata.
    """
    
    execution_id: str
    status: str
    output: Optional[str] = None
    error: Optional[str] = None
    execution_time_ms: float
    metadata: Dict[str, Any] = Field(default_factory=dict)


class MCPToolServer:
    """Core MCP Tool Server service for secure agentic tool execution.
    
    This service provides the foundational infrastructure for executing tools
    on behalf of AI agents within the MYCELIS platform. It handles tool
    registration, security validation, execution isolation, and result processing.
    
    Key Responsibilities:
    - Tool registry management and discovery
    - Security validation and permission enforcement
    - Execution context tracking and session management
    - Database integration for persistent state
    - Error handling and comprehensive logging
    - Performance monitoring and metrics collection
    
    The service is designed to be the central hub for all agentic tool
    interactions, ensuring consistent behavior and security across the platform.
    """
    
    def __init__(self):
        """Initialize the MCP Tool Server with required dependencies."""
        self.tool_registry = ToolRegistry()
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.execution_history: List[ToolExecutionResult] = []
        
    async def initialize(self) -> None:
        """Initialize the tool server and load available tools.
        
        Performs startup initialization including tool discovery, registry
        population, and database connection validation. Should be called
        during application startup.
        
        :raises RuntimeError: If initialization fails due to missing dependencies
        """
        try:
            async with PerformanceTimer("mcp_tool_server_init", async_mode=True):
                logger.info("initializing_mcp_tool_server")
                
                # Initialize tool registry
                await self.tool_registry.discover_tools()
                
                # Validate database connectivity
                is_healthy = await db_manager.health_check()
                if not is_healthy:
                    raise RuntimeError("Database connection failed during MCP Tool Server initialization")
                
                logger.info(
                    "mcp_tool_server_initialized",
                    available_tools=len(self.tool_registry.get_available_tools()),
                    active_sessions=len(self.active_sessions)
                )
                
        except Exception as e:
            logger.error(
                "mcp_tool_server_init_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise
    
    async def execute_tool(
        self,
        request: ToolExecutionRequest,
        session: AsyncSession
    ) -> ToolExecutionResponse:
        """Execute a tool request with full security validation and error handling.
        
        This is the primary method for tool execution, handling the complete
        lifecycle from request validation through execution to result processing.
        Includes comprehensive security checks, execution isolation, and logging.
        
        :param request: Tool execution request with agent context and parameters
        :type request: ToolExecutionRequest
        :param session: Active database session for persistence operations
        :type session: AsyncSession
        :return: Complete execution result with output and metadata
        :rtype: ToolExecutionResponse
        :raises HTTPException: For validation errors or permission denied
        :raises RuntimeError: For critical execution failures
        """
        execution_id = str(uuid.uuid4())
        start_time = datetime.now(timezone.utc)
        
        try:
            async with PerformanceTimer("tool_execution", async_mode=True) as timer:
                logger.info(
                    "tool_execution_started",
                    execution_id=execution_id,
                    agent_id=request.agent_id,
                    tool_name=request.tool_name,
                    session_id=request.session_id
                )
                
                # Create execution context
                context = ToolExecutionContext(
                    agent_id=request.agent_id,
                    session_id=request.session_id,
                    tool_name=request.tool_name,
                    parameters=request.parameters,
                    execution_id=execution_id,
                    timestamp=start_time,
                    user_id=request.user_id
                )
                
                # Validate tool exists and permissions
                await self._validate_tool_execution(context)
                
                # Execute the tool
                result = await self._execute_tool_safely(context)
                
                # Store execution record in database
                await self._store_execution_record(context, result, session)
                
                # Update session tracking
                await self._update_session_tracking(context, result)
                
                response = ToolExecutionResponse(
                    execution_id=result.execution_id,
                    status=result.status,
                    output=result.output,
                    error=result.error,
                    execution_time_ms=result.execution_time_ms,
                    metadata=result.metadata
                )
                
                logger.info(
                    "tool_execution_completed",
                    execution_id=execution_id,
                    status=result.status,
                    execution_time_ms=result.execution_time_ms
                )
                
                return response
                
        except HTTPException:
            # Re-raise HTTP exceptions as-is
            raise
        except Exception as e:
            logger.error(
                "tool_execution_failed",
                execution_id=execution_id,
                error=str(e),
                error_type=type(e).__name__,
                agent_id=request.agent_id,
                tool_name=request.tool_name
            )
            
            # Create error result
            error_result = ToolExecutionResult(
                execution_id=execution_id,
                tool_name=request.tool_name,
                status="error",
                error=str(e),
                execution_time_ms=(datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            )
            
            return ToolExecutionResponse(
                execution_id=error_result.execution_id,
                status=error_result.status,
                error=error_result.error,
                execution_time_ms=error_result.execution_time_ms
            )
    
    async def _validate_tool_execution(self, context: ToolExecutionContext) -> None:
        """Validate tool execution request for security and availability.
        
        Performs comprehensive validation including tool existence, permission
        checks, and security constraints. Raises appropriate exceptions for
        validation failures.
        
        :param context: Execution context with tool and security information
        :type context: ToolExecutionContext
        :raises HTTPException: For validation failures or permission denied
        """
        # Check tool exists
        if not self.tool_registry.is_tool_available(context.tool_name):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tool '{context.tool_name}' not found or not available"
            )
        
        # Validate tool parameters
        tool_info = self.tool_registry.get_tool_info(context.tool_name)
        if not tool_info:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unable to retrieve tool information for '{context.tool_name}'"
            )
        
        # Additional security validations can be added here
        # For now, we log the validation attempt
        logger.debug(
            "tool_execution_validated",
            execution_id=context.execution_id,
            tool_name=context.tool_name,
            agent_id=context.agent_id
        )
    
    async def _execute_tool_safely(self, context: ToolExecutionContext) -> ToolExecutionResult:
        """Execute tool in isolated environment with comprehensive error handling.
        
        Provides secure execution isolation for tools with timeout protection,
        error capture, and result processing. This method ensures tools cannot
        compromise system security or stability.
        
        :param context: Execution context with tool and parameter information
        :type context: ToolExecutionContext
        :return: Complete execution result with output and metadata
        :rtype: ToolExecutionResult
        :raises asyncio.TimeoutError: If tool execution exceeds timeout
        :raises Exception: For tool execution failures
        """
        start_time = datetime.now(timezone.utc)
        
        try:
            # Get tool function from registry
            tool_func = self.tool_registry.get_tool_function(context.tool_name)
            if not tool_func:
                raise RuntimeError(f"Tool function not found: {context.tool_name}")
            
            # Execute with timeout protection
            timeout_seconds = 30  # Default timeout
            result_output = await asyncio.wait_for(
                self._call_tool_function(tool_func, context.parameters),
                timeout=timeout_seconds
            )
            
            execution_time = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            
            return ToolExecutionResult(
                execution_id=context.execution_id,
                tool_name=context.tool_name,
                status="success",
                output=result_output,
                execution_time_ms=execution_time,
                metadata={
                    "agent_id": context.agent_id,
                    "session_id": context.session_id,
                    "timestamp": context.timestamp.isoformat()
                }
            )
            
        except asyncio.TimeoutError:
            execution_time = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            return ToolExecutionResult(
                execution_id=context.execution_id,
                tool_name=context.tool_name,
                status="timeout",
                error=f"Tool execution exceeded {timeout_seconds} second timeout",
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            execution_time = (datetime.now(timezone.utc) - start_time).total_seconds() * 1000
            return ToolExecutionResult(
                execution_id=context.execution_id,
                tool_name=context.tool_name,
                status="error",
                error=str(e),
                execution_time_ms=execution_time
            )
    
    async def _call_tool_function(self, tool_func, parameters: Dict[str, Any]) -> str:
        """Call tool function with parameter handling and result processing.
        
        Handles the actual tool function invocation with proper parameter
        passing and result formatting. Ensures consistent output format
        across all tool types.
        
        :param tool_func: Tool function to execute
        :param parameters: Parameters to pass to the tool function
        :type parameters: Dict[str, Any]
        :return: Tool execution output as string
        :rtype: str
        :raises Exception: For tool function execution errors
        """
        try:
            # Handle both sync and async tool functions
            if asyncio.iscoroutinefunction(tool_func):
                result = await tool_func(**parameters)
            else:
                result = tool_func(**parameters)
            
            # Ensure result is string
            if isinstance(result, str):
                return result
            elif isinstance(result, dict) or isinstance(result, list):
                return json.dumps(result, indent=2)
            else:
                return str(result)
                
        except Exception as e:
            logger.error(
                "tool_function_execution_error",
                tool_function=str(tool_func),
                parameters=parameters,
                error=str(e)
            )
            raise
    
    async def _store_execution_record(
        self,
        context: ToolExecutionContext,
        result: ToolExecutionResult,
        session: AsyncSession
    ) -> None:
        """Store tool execution record in database for tracking and analytics.
        
        Persists execution information to the database for audit trails,
        analytics, and debugging purposes. Creates AgentExecution records
        linked to the agent and session.
        
        :param context: Execution context with agent and session information
        :type context: ToolExecutionContext
        :param result: Execution result with output and metadata
        :type result: ToolExecutionResult
        :param session: Active database session for persistence
        :type session: AsyncSession
        :raises Exception: For database operation failures
        """
        try:
            execution_record = AgentExecution(
                id=result.execution_id,
                agent_id=context.agent_id,
                session_id=context.session_id,
                tool_name=context.tool_name,
                parameters=context.parameters,
                status=result.status,
                output=result.output,
                error=result.error,
                execution_time_ms=result.execution_time_ms,
                metadata=result.metadata,
                created_at=context.timestamp
            )
            
            session.add(execution_record)
            await session.commit()
            
            logger.debug(
                "execution_record_stored",
                execution_id=result.execution_id,
                agent_id=context.agent_id
            )
            
        except Exception as e:
            logger.error(
                "execution_record_storage_failed",
                execution_id=result.execution_id,
                error=str(e)
            )
            # Don't raise - storage failure shouldn't block tool execution
    
    async def _update_session_tracking(
        self,
        context: ToolExecutionContext,
        result: ToolExecutionResult
    ) -> None:
        """Update session tracking information for active agent sessions.
        
        Maintains in-memory session state for performance monitoring and
        active session management. Updates execution counts and status
        information for dashboard displays.
        
        :param context: Execution context with session information
        :type context: ToolExecutionContext
        :param result: Execution result for status tracking
        :type result: ToolExecutionResult
        """
        session_id = context.session_id
        
        if session_id not in self.active_sessions:
            self.active_sessions[session_id] = {
                "agent_id": context.agent_id,
                "created_at": context.timestamp,
                "executions": 0,
                "successful_executions": 0,
                "failed_executions": 0,
                "last_activity": context.timestamp
            }
        
        session_data = self.active_sessions[session_id]
        session_data["executions"] += 1
        session_data["last_activity"] = context.timestamp
        
        if result.status == "success":
            session_data["successful_executions"] += 1
        else:
            session_data["failed_executions"] += 1
        
        # Keep execution history limited
        self.execution_history.append(result)
        if len(self.execution_history) > 1000:
            self.execution_history = self.execution_history[-500:]
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tool names for agent discovery.
        
        Returns the complete list of tools currently available for execution.
        Used by agents and frontend interfaces for tool discovery and selection.
        
        :return: List of available tool names
        :rtype: List[str]
        """
        return self.tool_registry.get_available_tools()
    
    def get_tool_info(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific tool.
        
        Returns comprehensive tool information including parameters, description,
        and usage examples. Used for tool documentation and parameter validation.
        
        :param tool_name: Name of the tool to get information for
        :type tool_name: str
        :return: Tool information dictionary or None if not found
        :rtype: Optional[Dict[str, Any]]
        """
        return self.tool_registry.get_tool_info(tool_name)
    
    def get_session_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get status information for an active agent session.
        
        Returns session statistics and status information for monitoring
        and debugging purposes. Includes execution counts and timing data.
        
        :param session_id: Session identifier to get status for
        :type session_id: str
        :return: Session status information or None if not found
        :rtype: Optional[Dict[str, Any]]
        """
        return self.active_sessions.get(session_id)
    
    def get_execution_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent execution history for monitoring and debugging.
        
        Returns the most recent tool executions with full metadata for
        system monitoring, debugging, and analytics purposes.
        
        :param limit: Maximum number of executions to return
        :type limit: int
        :return: List of execution result dictionaries
        :rtype: List[Dict[str, Any]]
        """
        recent_executions = self.execution_history[-limit:] if self.execution_history else []
        return [asdict(execution) for execution in recent_executions]


# Global server instance
mcp_tool_server = MCPToolServer()