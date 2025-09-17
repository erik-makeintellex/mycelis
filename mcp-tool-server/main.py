"""
MCP Tool Server - Standalone FastAPI service for secure agentic tool execution.

This is the main entry point for the Model Context Protocol Tool Server, a
standalone FastAPI service that provides secure, isolated execution of tools
for AI agents within the MYCELIS platform.

Key Features:
- Independent service architecture for security isolation
- Comprehensive tool registry and execution management
- Health monitoring and observability endpoints
- Integration with MYCELIS authentication and logging
- Rate limiting and security controls

The service runs as a separate process from the main MYCELIS backend to
provide additional security isolation and scalability for tool execution.
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from config import settings
# Import actual tool implementations
from tools.internet_search import internet_search
from tools.file_writer import write_text_file, write_json_file, write_yaml_file, append_to_file
from tools.database_writer import write_database_record, update_database_record, delete_database_record
from tools.database_reader import read_database_record, query_database_records, search_database_records
from models.requests import ToolExecutionRequest, HealthCheckResponse
from models.responses import ToolExecutionResponse, ToolListResponse, ToolInfoResponse
from middleware.auth import verify_internal_token
from middleware.logging import setup_logging, get_logger
from middleware.rate_limit import RateLimiter

# Set up logging
setup_logging()
logger = get_logger(__name__)

# Global instances
tool_registry = ToolRegistry()
tool_executor = ToolExecutor()
rate_limiter = RateLimiter()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown operations.
    
    Handles initialization and cleanup of global resources including
    tool registry, executor, and external service connections.
    
    :param app: FastAPI application instance
    """
    logger.info("mcp_tool_server_starting")
    
    try:
        # Initialize tool registry and discover available tools
        await tool_registry.initialize()
        logger.info(
            "tool_registry_initialized", 
            available_tools=len(tool_registry.get_available_tools())
        )
        
        # Initialize tool executor
        await tool_executor.initialize()
        logger.info("tool_executor_initialized")
        
        # Initialize rate limiter
        await rate_limiter.initialize()
        logger.info("rate_limiter_initialized")
        
        logger.info(
            "mcp_tool_server_started",
            port=settings.PORT,
            environment=settings.ENVIRONMENT,
            available_tools=len(tool_registry.get_available_tools())
        )
        
        yield
        
    except Exception as e:
        logger.error(
            "mcp_tool_server_startup_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise
    
    finally:
        # Cleanup resources
        logger.info("mcp_tool_server_shutting_down")
        
        try:
            await tool_executor.cleanup()
            await rate_limiter.cleanup()
            logger.info("mcp_tool_server_shutdown_complete")
        except Exception as e:
            logger.error(
                "mcp_tool_server_shutdown_error",
                error=str(e)
            )


# Create FastAPI application with lifespan management
app = FastAPI(
    title="MCP Tool Server",
    description="Standalone service for secure AI agent tool execution",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
    lifespan=lifespan
)

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint for service monitoring and load balancing.
    
    Returns the current health status of the MCP Tool Server including
    service availability, tool registry status, and performance metrics.
    Used by orchestrators and monitoring systems.
    
    :return: Health check response with service status
    :rtype: HealthCheckResponse
    """
    try:
        # Check tool registry health
        registry_healthy = tool_registry.is_healthy()
        
        # Check tool executor health
        executor_healthy = await tool_executor.health_check()
        
        # Determine overall status
        if registry_healthy and executor_healthy:
            status_value = "healthy"
        elif registry_healthy or executor_healthy:
            status_value = "degraded"
        else:
            status_value = "unhealthy"
        
        response = HealthCheckResponse(
            status=status_value,
            service="mcp-tool-server",
            version="1.0.0",
            environment=settings.ENVIRONMENT,
            available_tools=len(tool_registry.get_available_tools()),
            uptime_seconds=tool_executor.get_uptime_seconds(),
            details={
                "tool_registry_healthy": registry_healthy,
                "tool_executor_healthy": executor_healthy,
                "rate_limiter_healthy": rate_limiter.is_healthy()
            }
        )
        
        # Return appropriate HTTP status
        if status_value == "unhealthy":
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content=response.dict()
            )
        
        return response
        
    except Exception as e:
        logger.error(
            "health_check_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "unhealthy",
                "service": "mcp-tool-server",
                "version": "1.0.0",
                "environment": settings.ENVIRONMENT,
                "error": str(e)
            }
        )


@app.get("/tools", response_model=ToolListResponse)
async def list_tools(
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """List all available tools with their basic information.
    
    Returns a comprehensive list of all tools available for execution
    including their names, descriptions, and basic metadata. Requires
    internal authentication token for security.
    
    :param _: Internal token verification dependency
    :return: List of available tools with metadata
    :rtype: ToolListResponse
    :raises HTTPException: For authentication failures
    """
    try:
        tools = tool_registry.get_all_tools_info()
        
        return ToolListResponse(
            tools=list(tools.keys()),
            count=len(tools),
            details=tools
        )
        
    except Exception as e:
        logger.error(
            "list_tools_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tools: {str(e)}"
        )


@app.get("/tools/{tool_name}", response_model=ToolInfoResponse)
async def get_tool_info(
    tool_name: str,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Get detailed information about a specific tool.
    
    Returns comprehensive information about a specific tool including
    parameters, documentation, usage examples, and execution metadata.
    Used for tool discovery and parameter validation.
    
    :param tool_name: Name of the tool to get information for
    :type tool_name: str
    :param _: Internal token verification dependency
    :return: Detailed tool information
    :rtype: ToolInfoResponse
    :raises HTTPException: For tool not found or authentication failures
    """
    try:
        tool_info = tool_registry.get_tool_info(tool_name)
        
        if not tool_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tool '{tool_name}' not found"
            )
        
        return ToolInfoResponse(
            name=tool_name,
            **tool_info
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "get_tool_info_failed",
            tool_name=tool_name,
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tool info: {str(e)}"
        )


@app.post("/execute", response_model=ToolExecutionResponse)
async def execute_tool(
    request: ToolExecutionRequest,
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Execute a tool with the provided parameters and return results.
    
    This is the main endpoint for tool execution. It handles security
    validation, rate limiting, execution isolation, and result processing.
    Requires internal authentication and applies comprehensive security controls.
    
    :param request: Tool execution request with parameters
    :type request: ToolExecutionRequest
    :param _: Internal token verification dependency
    :return: Tool execution result with output and metadata
    :rtype: ToolExecutionResponse
    :raises HTTPException: For validation, rate limiting, or execution failures
    """
    try:
        # Apply rate limiting
        await rate_limiter.check_limit(request.agent_id)
        
        # Validate tool exists
        if not tool_registry.is_tool_available(request.tool_name):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tool '{request.tool_name}' not found or not available"
            )
        
        # Execute the tool
        result = await tool_executor.execute_tool(request)
        
        logger.info(
            "tool_execution_completed",
            tool_name=request.tool_name,
            agent_id=request.agent_id,
            execution_id=result.execution_id,
            status=result.status,
            execution_time_ms=result.execution_time_ms
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "tool_execution_failed",
            tool_name=request.tool_name,
            agent_id=request.agent_id,
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Tool execution failed: {str(e)}"
        )


@app.get("/metrics")
async def get_metrics(
    _: Dict[str, Any] = Depends(verify_internal_token)
):
    """Get service metrics and performance statistics.
    
    Returns comprehensive metrics about tool execution, performance,
    and service health for monitoring and debugging purposes.
    
    :param _: Internal token verification dependency
    :return: Service metrics and statistics
    :rtype: Dict[str, Any]
    """
    try:
        return {
            "tool_registry": tool_registry.get_metrics(),
            "tool_executor": await tool_executor.get_metrics(),
            "rate_limiter": rate_limiter.get_metrics(),
            "service": {
                "uptime_seconds": tool_executor.get_uptime_seconds(),
                "environment": settings.ENVIRONMENT,
                "version": "1.0.0"
            }
        }
        
    except Exception as e:
        logger.error(
            "get_metrics_failed",
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get metrics: {str(e)}"
        )


if __name__ == "__main__":
    """Main entry point for running the MCP Tool Server directly."""
    
    # Configure uvicorn for production-ready operation
    uvicorn_config = {
        "app": "main:app",
        "host": settings.HOST,
        "port": settings.PORT,
        "log_level": settings.LOG_LEVEL.lower(),
        "reload": settings.ENVIRONMENT == "development",
        "workers": 1 if settings.ENVIRONMENT == "development" else settings.WORKERS,
    }
    
    logger.info(
        "starting_mcp_tool_server",
        host=settings.HOST,
        port=settings.PORT,
        environment=settings.ENVIRONMENT,
        workers=uvicorn_config["workers"]
    )
    
    uvicorn.run(**uvicorn_config)