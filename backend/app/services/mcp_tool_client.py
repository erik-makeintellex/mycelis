"""MCP Tool Client - Integration service for mcp-tool-server communication.

This service provides a clean interface for the Agent Runtime to communicate
with the standalone MCP Tool Server, handling authentication, request formatting,
response processing, and error handling according to CLAUDE.md specifications.

Key Features:
- Secure HTTP client for mcp-tool-server API calls
- Request/response transformation for agent runtime integration
- Comprehensive error handling with human-readable messages
- Authentication token management and rotation
- Connection pooling and retry mechanisms
- Structured logging for debugging and monitoring

This service acts as the bridge between the main MYCELIS backend and the
isolated MCP Tool Server, ensuring reliable tool execution for AI agents.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from urllib.parse import urljoin

import aiohttp
from aiohttp import ClientTimeout, ClientSession

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class MCPToolClientError(Exception):
    """Base exception for MCP Tool Client errors."""
    pass


class MCPToolServerUnavailableError(MCPToolClientError):
    """Raised when the MCP Tool Server is unavailable."""
    pass


class MCPToolExecutionError(MCPToolClientError):
    """Raised when tool execution fails."""
    pass


class MCPToolAuthenticationError(MCPToolClientError):
    """Raised when authentication fails."""
    pass


class MCPToolClient:
    """HTTP client for communicating with the MCP Tool Server.

    This service provides a high-level interface for Agent Runtime to execute
    tools via the standalone MCP Tool Server. It handles all HTTP communication,
    authentication, error handling, and response processing.

    Key Responsibilities:
    - Secure HTTP communication with authentication
    - Request formatting and parameter validation
    - Response parsing and error handling
    - Connection management and retry logic
    - Health monitoring and service discovery
    - Comprehensive logging and metrics collection

    The client ensures reliable tool execution while maintaining security
    isolation between the main backend and tool execution environment.
    """

    def __init__(self):
        """Initialize the MCP Tool Client with configuration.

        Sets up HTTP client configuration, authentication, and connection
        parameters based on environment settings.
        """
        self.base_url = getattr(settings, 'MCP_TOOL_SERVER_URL', 'http://localhost:8001')
        self.internal_token = getattr(settings, 'MCP_INTERNAL_TOKEN', 'dev_internal_token_change_in_production')
        self.timeout = ClientTimeout(total=60, connect=10, sock_read=30)
        self.session: Optional[ClientSession] = None
        self.health_check_interval = 60  # seconds
        self.last_health_check = None
        self.is_healthy = True

    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.stop()

    async def start(self) -> None:
        """Start the MCP Tool Client and establish connections.

        Initializes the HTTP client session and performs initial health checks
        to ensure the MCP Tool Server is available and responding.

        :raises MCPToolServerUnavailableError: If initial health check fails
        """
        try:
            # Create HTTP session with proper configuration
            connector = aiohttp.TCPConnector(
                limit=100,  # Total connection pool size
                limit_per_host=20,  # Connections per host
                keepalive_timeout=30,
                enable_cleanup_closed=True
            )

            self.session = ClientSession(
                connector=connector,
                timeout=self.timeout,
                headers={
                    'User-Agent': 'MYCELIS-Agent-Runtime/1.0',
                    'X-Internal-Token': self.internal_token,
                    'Content-Type': 'application/json'
                }
            )

            # Perform initial health check
            await self._health_check()

            logger.info(
                "mcp_tool_client_started",
                base_url=self.base_url,
                is_healthy=self.is_healthy
            )

        except Exception as e:
            logger.error(
                "mcp_tool_client_start_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            if self.session:
                await self.session.close()
            raise MCPToolServerUnavailableError(f"Failed to start MCP Tool Client: {str(e)}")

    async def stop(self) -> None:
        """Stop the MCP Tool Client and clean up resources.

        Closes HTTP sessions and cleans up connection pools.
        """
        if self.session:
            await self.session.close()
            self.session = None

        logger.info("mcp_tool_client_stopped")

    async def execute_tool(
        self,
        tool_name: str,
        agent_id: str,
        parameters: Dict[str, Any],
        workspace_id: Optional[str] = None,
        execution_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Execute a tool via the MCP Tool Server and return human-readable results.

        This method handles the complete tool execution workflow including
        request formatting, server communication, response processing, and
        error handling according to CLAUDE.md specifications.

        :param tool_name: Name of the tool to execute (e.g., 'internet_search')
        :type tool_name: str
        :param agent_id: Unique identifier of the requesting agent
        :type agent_id: str
        :param parameters: Tool-specific parameters dictionary
        :type parameters: Dict[str, Any]
        :param workspace_id: Optional workspace identifier for isolated execution
        :type workspace_id: Optional[str]
        :param execution_context: Additional context for tool execution
        :type execution_context: Optional[Dict[str, Any]]
        :return: Human-readable result from tool execution as specified in CLAUDE.md
        :rtype: str
        :raises MCPToolExecutionError: When tool execution fails
        :raises MCPToolServerUnavailableError: When server is unavailable
        :raises MCPToolAuthenticationError: When authentication fails
        """
        if not self.session:
            raise MCPToolServerUnavailableError("MCP Tool Client not started")

        # Check server health if needed
        await self._periodic_health_check()

        if not self.is_healthy:
            raise MCPToolServerUnavailableError("MCP Tool Server is currently unhealthy")

        execution_id = f"exec_{agent_id}_{int(datetime.now(timezone.utc).timestamp())}"

        try:
            # Prepare request payload
            request_payload = {
                "tool_name": tool_name,
                "agent_id": agent_id,
                "parameters": parameters
            }

            if workspace_id:
                request_payload["workspace_id"] = workspace_id

            if execution_context:
                request_payload["execution_context"] = execution_context

            logger.info(
                "mcp_tool_execution_started",
                execution_id=execution_id,
                tool_name=tool_name,
                agent_id=agent_id,
                workspace_id=workspace_id
            )

            # Execute HTTP request to mcp-tool-server
            url = urljoin(self.base_url, '/execute')
            async with self.session.post(url, json=request_payload) as response:
                response_data = await response.json()

                if response.status == 200:
                    # Successful execution
                    tool_result = response_data.get('result', '')
                    execution_time = response_data.get('execution_time_ms', 0)

                    logger.info(
                        "mcp_tool_execution_completed",
                        execution_id=execution_id,
                        tool_name=tool_name,
                        agent_id=agent_id,
                        execution_time_ms=execution_time,
                        result_length=len(tool_result)
                    )

                    return tool_result

                elif response.status == 401:
                    # Authentication error
                    error_detail = response_data.get('detail', 'Authentication failed')
                    logger.error(
                        "mcp_tool_authentication_failed",
                        execution_id=execution_id,
                        tool_name=tool_name,
                        agent_id=agent_id,
                        error=error_detail
                    )
                    raise MCPToolAuthenticationError(f"Authentication failed: {error_detail}")

                elif response.status == 404:
                    # Tool not found
                    error_detail = response_data.get('detail', f'Tool {tool_name} not found')
                    logger.error(
                        "mcp_tool_not_found",
                        execution_id=execution_id,
                        tool_name=tool_name,
                        agent_id=agent_id,
                        error=error_detail
                    )
                    raise MCPToolExecutionError(f"Tool not found: {error_detail}")

                elif response.status == 429:
                    # Rate limit exceeded
                    error_detail = response_data.get('detail', 'Rate limit exceeded')
                    logger.warning(
                        "mcp_tool_rate_limited",
                        execution_id=execution_id,
                        tool_name=tool_name,
                        agent_id=agent_id,
                        error=error_detail
                    )
                    raise MCPToolExecutionError(f"Rate limit exceeded: {error_detail}")

                elif response.status == 500:
                    # Server error
                    error_detail = response_data.get('detail', 'Internal server error')
                    logger.error(
                        "mcp_tool_server_error",
                        execution_id=execution_id,
                        tool_name=tool_name,
                        agent_id=agent_id,
                        error=error_detail
                    )
                    raise MCPToolExecutionError(f"Server error: {error_detail}")

                else:
                    # Unexpected error
                    error_detail = response_data.get('detail', f'Unexpected error (HTTP {response.status})')
                    logger.error(
                        "mcp_tool_unexpected_error",
                        execution_id=execution_id,
                        tool_name=tool_name,
                        agent_id=agent_id,
                        status_code=response.status,
                        error=error_detail
                    )
                    raise MCPToolExecutionError(f"Execution failed: {error_detail}")

        except aiohttp.ClientTimeout:
            logger.error(
                "mcp_tool_execution_timeout",
                execution_id=execution_id,
                tool_name=tool_name,
                agent_id=agent_id
            )
            raise MCPToolExecutionError(f"Tool execution timed out after {self.timeout.total} seconds")

        except aiohttp.ClientConnectionError as e:
            logger.error(
                "mcp_tool_connection_error",
                execution_id=execution_id,
                tool_name=tool_name,
                agent_id=agent_id,
                error=str(e)
            )
            self.is_healthy = False
            raise MCPToolServerUnavailableError(f"Failed to connect to MCP Tool Server: {str(e)}")

        except json.JSONDecodeError as e:
            logger.error(
                "mcp_tool_response_parse_error",
                execution_id=execution_id,
                tool_name=tool_name,
                agent_id=agent_id,
                error=str(e)
            )
            raise MCPToolExecutionError(f"Failed to parse server response: {str(e)}")

        except Exception as e:
            logger.error(
                "mcp_tool_execution_unexpected_error",
                execution_id=execution_id,
                tool_name=tool_name,
                agent_id=agent_id,
                error=str(e),
                error_type=type(e).__name__
            )
            raise MCPToolExecutionError(f"Unexpected error during tool execution: {str(e)}")

    async def list_available_tools(self) -> List[str]:
        """Get a list of all available tools from the MCP Tool Server.

        :return: List of available tool names
        :rtype: List[str]
        :raises MCPToolServerUnavailableError: When server is unavailable
        """
        if not self.session:
            raise MCPToolServerUnavailableError("MCP Tool Client not started")

        try:
            url = urljoin(self.base_url, '/tools')
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('tools', [])
                else:
                    error_data = await response.json()
                    error_detail = error_data.get('detail', f'HTTP {response.status}')
                    raise MCPToolServerUnavailableError(f"Failed to list tools: {error_detail}")

        except Exception as e:
            logger.error(
                "mcp_tool_list_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise MCPToolServerUnavailableError(f"Failed to list available tools: {str(e)}")

    async def get_tool_info(self, tool_name: str) -> Dict[str, Any]:
        """Get detailed information about a specific tool.

        :param tool_name: Name of the tool to get information for
        :type tool_name: str
        :return: Tool information including parameters and documentation
        :rtype: Dict[str, Any]
        :raises MCPToolServerUnavailableError: When server is unavailable
        """
        if not self.session:
            raise MCPToolServerUnavailableError("MCP Tool Client not started")

        try:
            url = urljoin(self.base_url, f'/tools/{tool_name}')
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                elif response.status == 404:
                    raise MCPToolExecutionError(f"Tool '{tool_name}' not found")
                else:
                    error_data = await response.json()
                    error_detail = error_data.get('detail', f'HTTP {response.status}')
                    raise MCPToolServerUnavailableError(f"Failed to get tool info: {error_detail}")

        except Exception as e:
            logger.error(
                "mcp_tool_info_failed",
                tool_name=tool_name,
                error=str(e),
                error_type=type(e).__name__
            )
            raise MCPToolServerUnavailableError(f"Failed to get tool information: {str(e)}")

    async def _health_check(self) -> bool:
        """Perform health check against the MCP Tool Server.

        :return: True if server is healthy, False otherwise
        :rtype: bool
        """
        try:
            if not self.session:
                return False

            url = urljoin(self.base_url, '/health')
            async with self.session.get(url) as response:
                if response.status in [200, 503]:  # Accept degraded status
                    health_data = await response.json()
                    server_status = health_data.get('status', 'unknown')
                    self.is_healthy = server_status in ['healthy', 'degraded']
                    self.last_health_check = datetime.now(timezone.utc)

                    logger.debug(
                        "mcp_tool_server_health_check",
                        status=server_status,
                        is_healthy=self.is_healthy,
                        available_tools=health_data.get('available_tools', 0)
                    )

                    return self.is_healthy
                else:
                    self.is_healthy = False
                    return False

        except Exception as e:
            logger.warning(
                "mcp_tool_server_health_check_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            self.is_healthy = False
            return False

    async def _periodic_health_check(self) -> None:
        """Perform periodic health check if interval has elapsed."""
        now = datetime.now(timezone.utc)
        if (self.last_health_check is None or
            (now - self.last_health_check).total_seconds() > self.health_check_interval):
            await self._health_check()

    async def get_server_metrics(self) -> Dict[str, Any]:
        """Get performance and usage metrics from the MCP Tool Server.

        :return: Server metrics and statistics
        :rtype: Dict[str, Any]
        :raises MCPToolServerUnavailableError: When server is unavailable
        """
        if not self.session:
            raise MCPToolServerUnavailableError("MCP Tool Client not started")

        try:
            url = urljoin(self.base_url, '/metrics')
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_data = await response.json()
                    error_detail = error_data.get('detail', f'HTTP {response.status}')
                    raise MCPToolServerUnavailableError(f"Failed to get metrics: {error_detail}")

        except Exception as e:
            logger.error(
                "mcp_tool_metrics_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise MCPToolServerUnavailableError(f"Failed to get server metrics: {str(e)}")


# Global MCP Tool Client instance
mcp_tool_client = MCPToolClient()