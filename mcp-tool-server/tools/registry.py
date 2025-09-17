"""
Tool Registry - Central registry for tool discovery and management.

This module provides the central registry for all available tools in the
MCP Tool Server. Handles tool discovery, registration, metadata management,
and provides interfaces for tool lookup and validation.

Registry Features:
- Automatic tool discovery and registration
- Tool metadata and documentation management
- Version tracking and compatibility validation
- Health monitoring and availability checking
- Performance metrics and usage tracking
"""

import inspect
import importlib
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path

from config import settings
from middleware.logging import get_logger

logger = get_logger(__name__)


class ToolRegistry:
    """Central registry for tool discovery and management.
    
    Manages the complete lifecycle of tools including discovery, registration,
    metadata extraction, and availability checking. Provides the primary
    interface for tool lookup and validation within the MCP Tool Server.
    
    Key Responsibilities:
    - Automatic discovery of available tools
    - Tool metadata extraction and validation
    - Health monitoring and availability tracking
    - Performance metrics collection
    - Tool documentation and parameter specifications
    
    The registry is designed to be extensible and maintainable while
    providing fast lookup and validation for tool execution.
    """
    
    def __init__(self):
        """Initialize the tool registry with empty state."""
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.tool_functions: Dict[str, Callable] = {}
        self.health_status: Dict[str, bool] = {}
        self.metrics: Dict[str, Any] = {
            "tools_registered": 0,
            "tools_healthy": 0,
            "last_discovery": None
        }
        
    async def initialize(self) -> None:
        """Initialize the tool registry and discover available tools.
        
        Performs initial tool discovery, registration, and validation.
        This method should be called during application startup to
        populate the registry with available tools.
        
        :raises RuntimeError: If critical tool discovery fails
        """
        try:
            logger.info("tool_registry_initializing")
            
            # Discover and register tools
            await self.discover_tools()
            
            # Validate all registered tools
            await self._validate_tools()
            
            logger.info(
                "tool_registry_initialized",
                tools_registered=len(self.tools),
                tools_healthy=len([t for t in self.health_status.values() if t])
            )
            
        except Exception as e:
            logger.error(
                "tool_registry_init_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise RuntimeError(f"Tool registry initialization failed: {str(e)}")
    
    async def discover_tools(self) -> None:
        """Discover and register all available tools.
        
        Automatically discovers tools by scanning the tools directory
        and registering functions that follow the tool interface pattern.
        Updates registry state and metrics.
        """
        try:
            logger.info("tool_discovery_started")
            
            # For now, manually register the basic tools
            # In production, this would scan directories and import modules
            self._register_placeholder_tools()
            
            self.metrics["tools_registered"] = len(self.tools)
            self.metrics["last_discovery"] = "2024-01-01T00:00:00Z"  # Placeholder
            
            logger.info(
                "tool_discovery_completed",
                tools_discovered=len(self.tools)
            )
            
        except Exception as e:
            logger.error(
                "tool_discovery_failed",
                error=str(e)
            )
            raise
    
    def _register_placeholder_tools(self) -> None:
        """Register placeholder tools for basic service functionality.
        
        This is a temporary implementation that registers basic tool
        metadata for the core tools. In production, this would be
        replaced by actual tool discovery and registration.
        """
        # Register internet_search tool
        self.tools["internet_search"] = {
            "name": "internet_search",
            "description": "Perform internet searches and return structured results",
            "parameters": {
                "query": {
                    "type": "string",
                    "description": "Search query to execute",
                    "required": True
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return",
                    "default": 10,
                    "minimum": 1,
                    "maximum": 50
                },
                "safe_search": {
                    "type": "boolean", 
                    "description": "Enable safe search filtering",
                    "default": True
                }
            },
            "examples": [
                {
                    "description": "Basic web search",
                    "parameters": {"query": "Python programming tutorials"},
                    "expected_output": "Structured search results with titles, URLs, and descriptions"
                }
            ],
            "security_requirements": ["Rate limiting", "Query sanitization"],
            "performance_notes": {
                "typical_response_time_ms": 1500,
                "rate_limit": "60 requests per minute"
            }
        }
        
        # Register file_writer tool
        self.tools["file_writer"] = {
            "name": "file_writer",
            "description": "Write text files within the secure workspace",
            "parameters": {
                "file_path": {
                    "type": "string",
                    "description": "Path where the file should be written",
                    "required": True
                },
                "content": {
                    "type": "string",
                    "description": "Text content to write to the file",
                    "required": True
                },
                "create_backup": {
                    "type": "boolean",
                    "description": "Whether to create a backup before overwriting",
                    "default": True
                }
            },
            "examples": [
                {
                    "description": "Create a simple text file",
                    "parameters": {
                        "file_path": "notes.txt",
                        "content": "Meeting notes from today"
                    },
                    "expected_output": "Success: File 'notes.txt' has been written successfully."
                }
            ],
            "security_requirements": ["Workspace path validation", "File size limits"],
            "performance_notes": {
                "typical_response_time_ms": 50,
                "max_file_size_mb": 10
            }
        }
        
        # Register database_writer tool
        self.tools["database_writer"] = {
            "name": "database_writer",
            "description": "Store structured data for agent collaboration",
            "parameters": {
                "agent_id": {
                    "type": "string",
                    "description": "Agent identifier storing the record",
                    "required": True
                },
                "record_type": {
                    "type": "string",
                    "description": "Type classification for the record",
                    "required": True
                },
                "data": {
                    "type": "object",
                    "description": "Structured data payload to store",
                    "required": True
                }
            },
            "examples": [
                {
                    "description": "Store task results",
                    "parameters": {
                        "agent_id": "agent_001",
                        "record_type": "task_result",
                        "data": {"status": "completed", "output": "Task finished successfully"}
                    },
                    "expected_output": "Success: Record stored with ID: uuid-string"
                }
            ],
            "security_requirements": ["Data validation", "Agent authorization"],
            "performance_notes": {
                "typical_response_time_ms": 100,
                "max_data_size_kb": 1024
            }
        }
        
        # Register database_reader tool
        self.tools["database_reader"] = {
            "name": "database_reader", 
            "description": "Retrieve structured data with filtering and pagination",
            "parameters": {
                "agent_id": {
                    "type": "string",
                    "description": "Optional filter by agent ID",
                    "required": False
                },
                "record_type": {
                    "type": "string",
                    "description": "Optional filter by record type",
                    "required": False
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of records to return",
                    "default": 50,
                    "minimum": 1,
                    "maximum": 1000
                }
            },
            "examples": [
                {
                    "description": "Get all records for an agent",
                    "parameters": {"agent_id": "agent_001", "limit": 10},
                    "expected_output": "JSON array of structured records with metadata"
                }
            ],
            "security_requirements": ["Agent authorization", "Data filtering"],
            "performance_notes": {
                "typical_response_time_ms": 75,
                "max_records_per_query": 1000
            }
        }
        
        # Initialize health status for all tools
        for tool_name in self.tools.keys():
            self.health_status[tool_name] = True
    
    async def _validate_tools(self) -> None:
        """Validate all registered tools for proper interface compliance.
        
        Performs comprehensive validation of all registered tools to ensure
        they meet interface requirements and can be executed safely.
        Updates health status based on validation results.
        """
        for tool_name, tool_info in self.tools.items():
            try:
                # Basic validation - check required fields
                required_fields = ["name", "description", "parameters"]
                for field in required_fields:
                    if field not in tool_info:
                        raise ValueError(f"Missing required field: {field}")
                
                # Validate parameters structure
                if not isinstance(tool_info["parameters"], dict):
                    raise ValueError("Parameters must be a dictionary")
                
                self.health_status[tool_name] = True
                logger.debug("tool_validation_passed", tool_name=tool_name)
                
            except Exception as e:
                self.health_status[tool_name] = False
                logger.warning(
                    "tool_validation_failed",
                    tool_name=tool_name,
                    error=str(e)
                )
        
        self.metrics["tools_healthy"] = len([t for t in self.health_status.values() if t])
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tool names.
        
        Returns a list of all tool names that are currently registered
        and healthy. Used for tool discovery and validation.
        
        :return: List of available tool names
        :rtype: List[str]
        """
        return [
            name for name, healthy in self.health_status.items() 
            if healthy
        ]
    
    def is_tool_available(self, tool_name: str) -> bool:
        """Check if a specific tool is available for execution.
        
        Validates that the tool is registered and healthy for execution.
        Used during request validation and tool routing.
        
        :param tool_name: Name of the tool to check
        :type tool_name: str
        :return: True if tool is available, False otherwise
        :rtype: bool
        """
        return (
            tool_name in self.tools and 
            self.health_status.get(tool_name, False)
        )
    
    def get_tool_info(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific tool.
        
        Returns comprehensive tool information including parameters,
        documentation, examples, and metadata. Used for tool
        documentation and parameter validation.
        
        :param tool_name: Name of the tool to get information for
        :type tool_name: str
        :return: Tool information dictionary or None if not found
        :rtype: Optional[Dict[str, Any]]
        """
        if tool_name not in self.tools:
            return None
        
        tool_info = self.tools[tool_name].copy()
        tool_info["available"] = self.health_status.get(tool_name, False)
        return tool_info
    
    def get_all_tools_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all registered tools.
        
        Returns a dictionary mapping tool names to their complete
        information including availability status. Used for
        comprehensive tool discovery and documentation.
        
        :return: Dictionary of all tool information
        :rtype: Dict[str, Dict[str, Any]]
        """
        result = {}
        for tool_name, tool_info in self.tools.items():
            result[tool_name] = tool_info.copy()
            result[tool_name]["available"] = self.health_status.get(tool_name, False)
        
        return result
    
    def get_tool_function(self, tool_name: str) -> Optional[Callable]:
        """Get the executable function for a specific tool.
        
        Returns the actual function that implements the tool for
        execution. This is a placeholder that would be replaced
        with actual function lookup in production.
        
        :param tool_name: Name of the tool to get function for
        :type tool_name: str
        :return: Tool function or None if not found
        :rtype: Optional[Callable]
        """
        # Placeholder - in production this would return actual functions
        return self.tool_functions.get(tool_name)
    
    def is_healthy(self) -> bool:
        """Check if the tool registry is operating normally.
        
        Returns the overall health status of the tool registry
        including tool availability and registry operation status.
        
        :return: True if registry is healthy, False otherwise
        :rtype: bool
        """
        if not self.tools:
            return False
        
        healthy_tools = len([t for t in self.health_status.values() if t])
        total_tools = len(self.tools)
        
        # Consider healthy if at least 50% of tools are available
        return healthy_tools >= (total_tools * 0.5)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get registry metrics and statistics for monitoring.
        
        Returns comprehensive metrics about tool registry performance,
        health status, and operation statistics for monitoring and
        debugging purposes.
        
        :return: Registry metrics and statistics
        :rtype: Dict[str, Any]
        """
        return {
            **self.metrics,
            "tools_healthy": len([t for t in self.health_status.values() if t]),
            "tools_unhealthy": len([t for t in self.health_status.values() if not t]),
            "health_percentage": round(
                len([t for t in self.health_status.values() if t]) / max(1, len(self.tools)) * 100, 
                2
            ),
            "available_tools": self.get_available_tools()
        }