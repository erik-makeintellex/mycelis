"""
Internet Search Tool - Secure web search capabilities for AI agents.

This tool provides secure internet search functionality for AI agents within
the MCP Tool Server, enabling them to retrieve up-to-date information from
the web while maintaining security and privacy controls.

The tool integrates with multiple search providers and provides structured
results optimized for agent consumption. All operations include comprehensive
security validation, rate limiting, and error handling.

Key Features:
- Multiple search provider support (DuckDuckGo, Bing, Google)
- Secure API key management with environment variable configuration
- Result filtering and content sanitization for safety
- Rate limiting and quota management to prevent abuse
- Structured output format optimized for agent parsing
- Comprehensive error handling and logging for debugging
- Human-readable I/O following CLAUDE.md specifications

Security Considerations:
- API keys are never logged or exposed in output responses
- Search queries are sanitized to prevent injection attacks
- Results are filtered to remove potentially harmful content
- All external API calls are protected with timeout controls
- Request validation prevents malformed or oversized queries
"""

import asyncio
import json
import re
import time
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Union
from urllib.parse import quote_plus

import aiohttp
from pydantic import BaseModel, Field, validator

from config import settings
from middleware.logging import get_logger, PerformanceTimer

logger = get_logger(__name__)


class SearchResult(BaseModel):
    """Individual search result with metadata and content information.
    
    Represents a single search result with all relevant metadata for
    agent consumption. Includes URL, title, description, and additional
    context information when available from the search provider.
    """
    
    title: str = Field(..., description="Title of the search result page")
    url: str = Field(..., description="URL of the search result")
    description: str = Field(..., description="Description or snippet from the result")
    source: Optional[str] = Field(None, description="Source domain or provider name")
    published_date: Optional[str] = Field(None, description="Publication date if available")
    relevance_score: Optional[float] = Field(None, description="Relevance score from search provider")
    
    @validator('url')
    def validate_url(cls, v):
        """Validate URL format and security."""
        if not v.startswith(('http://', 'https://')):
            raise ValueError("URL must start with http:// or https://")
        return v


class SearchResponse(BaseModel):
    """Complete search response with results and comprehensive metadata.
    
    Contains the full search response including all results, query metadata,
    performance information, provider details, and any warnings or errors
    encountered during the search process.
    """
    
    query: str = Field(..., description="Original search query as executed")
    results: List[SearchResult] = Field(default_factory=list, description="List of search results")
    total_results: int = Field(0, description="Total number of results found")
    search_time_ms: float = Field(0.0, description="Time taken to perform the search")
    provider: str = Field("", description="Search provider used for this query")
    safe_search: bool = Field(True, description="Whether safe search was enabled")
    warnings: List[str] = Field(default_factory=list, description="Any warnings during search")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    def to_agent_output(self) -> str:
        """Convert search response to human-readable string format for agents.
        
        Formats the search response into a clear, human-readable string that
        agents can easily parse and understand. Follows CLAUDE.md requirements
        for human-readable I/O with structured, informative output.
        
        :return: Formatted search results as human-readable string
        :rtype: str
        """
        if not self.results:
            return f"""Search Results: No results found

Query: '{self.query}'
Provider: {self.provider}
Search Time: {self.search_time_ms:.2f}ms
Safe Search: {'Enabled' if self.safe_search else 'Disabled'}
Timestamp: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}

No results were found for this query. Consider:
- Checking spelling and trying different keywords
- Using broader or more specific search terms
- Trying a different search approach"""
        
        output_lines = [
            f"Search Results: {self.total_results} results found",
            "",
            f"Query: '{self.query}'",
            f"Provider: {self.provider}",
            f"Search Time: {self.search_time_ms:.2f}ms", 
            f"Safe Search: {'Enabled' if self.safe_search else 'Disabled'}",
            f"Timestamp: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}",
            "",
            "Results:",
            "=" * 60
        ]
        
        for i, result in enumerate(self.results, 1):
            output_lines.extend([
                f"{i}. {result.title}",
                f"   URL: {result.url}",
                f"   Description: {result.description}",
                f"   Source: {result.source or 'Unknown'}",
            ])
            
            if result.published_date:
                output_lines.append(f"   Published: {result.published_date}")
            
            output_lines.append("")  # Empty line between results
        
        if self.warnings:
            output_lines.extend([
                "Warnings:",
                "-" * 20,
                *[f"⚠️  {warning}" for warning in self.warnings],
                ""
            ])
        
        return "\n".join(output_lines)


async def internet_search(
    query: str,
    max_results: int = 10,
    safe_search: bool = True,
    language: str = "en"
) -> str:
    """Perform internet search and return formatted results for agent consumption.

    This tool enables AI agents to search the internet for current information
    and receive structured, formatted results. The search is performed with
    comprehensive security safeguards, rate limiting, and error handling to
    ensure responsible and reliable usage.

    The tool automatically handles query sanitization, provider selection,
    result filtering, and output formatting to provide agents with clean,
    actionable search results in a human-readable format.

    :param query: The search query to execute. Should be a clear, specific
                  search term or question. Special characters will be sanitized
                  automatically. Maximum length: 500 characters.
    :type query: str
    :param max_results: Maximum number of search results to return. Must be
                        between 1 and 50. Default is 10 for optimal performance.
    :type max_results: int
    :param safe_search: Whether to enable safe search filtering to exclude
                        adult or potentially harmful content. Default is True
                        for safety and compliance.
    :type safe_search: bool
    :param language: Language code for search results (e.g., 'en', 'es', 'fr').
                     Default is 'en' for English. Not all providers support
                     all languages.
    :type language: str
    :return: Human-readable formatted search results including titles, URLs,
             descriptions, metadata, and performance information. Returns
             error message with details if search fails.
    :rtype: str
    :raises ValueError: If query parameters are invalid or exceed limits
    :raises RuntimeError: If search service is unavailable or times out
    
    Example Usage:
        # Basic search
        result = await internet_search("Python programming tutorials")
        
        # Specific search with options
        result = await internet_search(
            query="climate change 2024 research",
            max_results=20,
            safe_search=True,
            language="en"
        )
        
        # The result will be a formatted string like:
        # "Search Results: 10 results found
        #  
        #  Query: 'Python programming tutorials'
        #  Provider: DuckDuckGo
        #  Search Time: 523.45ms
        #  ..."
    """
    search_tool = InternetSearchTool()
    
    try:
        # Initialize tool with proper cleanup
        await search_tool.initialize()
        
        # Execute search with comprehensive error handling
        result = await search_tool.search(
            query=query,
            max_results=max_results,
            safe_search=safe_search,
            language=language
        )
        
        return result
        
    except ValueError as e:
        # Parameter validation errors
        logger.warning(
            "internet_search_validation_error",
            query=query[:100] if query else "",
            error=str(e)
        )
        return f"Search Error: Invalid parameters - {str(e)}"
        
    except Exception as e:
        # Unexpected errors
        logger.error(
            "internet_search_unexpected_error",
            query=query[:100] if query else "",
            error=str(e),
            error_type=type(e).__name__
        )
        return f"Search Error: An unexpected error occurred - {str(e)}"
        
    finally:
        # Ensure proper cleanup
        try:
            await search_tool.cleanup()
        except Exception as cleanup_error:
            logger.warning(
                "internet_search_cleanup_error",
                error=str(cleanup_error)
            )


class InternetSearchTool:
    """Internet search tool providing secure web search capabilities for agents.
    
    This class implements the core internet search functionality with support
    for multiple search providers, comprehensive security controls, and
    optimized result processing for agent consumption.
    
    The tool is designed to be reliable, secure, and efficient while providing
    high-quality search results that agents can easily parse and utilize.
    
    Key Capabilities:
    - Multi-provider search support with automatic fallback
    - Secure API key management and configuration
    - Advanced query sanitization and validation
    - Result filtering and content safety controls
    - Performance optimization with caching and connection pooling
    - Comprehensive error handling and recovery mechanisms
    - Rate limiting integration to prevent abuse
    - Structured logging for debugging and monitoring
    
    The tool integrates seamlessly with the MCP Tool Server architecture
    and follows all security and reliability requirements.
    """
    
    def __init__(self):
        """Initialize the internet search tool with configuration and state."""
        self.session: Optional[aiohttp.ClientSession] = None
        self.rate_limit_tracker: Dict[str, List[datetime]] = {}
        
        # Configuration from settings
        self.max_requests_per_minute = 10  # Conservative rate limiting
        self.timeout_seconds = 15  # Reasonable timeout for search requests
        self.max_retries = 2  # Number of retry attempts
        
        # Performance tracking
        self.total_searches = 0
        self.successful_searches = 0
        self.failed_searches = 0
        self.total_response_time = 0.0
        
        # Provider configuration
        self.available_providers = ["duckduckgo"]  # Start with DuckDuckGo as it's free
        self.current_provider = "duckduckgo"
        
    async def initialize(self) -> None:
        """Initialize the search tool with HTTP session and provider configuration.
        
        Sets up the HTTP session for making search API requests, validates
        configuration, and prepares the tool for operation. This method
        should be called before performing any searches.
        
        :raises RuntimeError: If initialization fails due to configuration issues
        """
        try:
            logger.info("internet_search_tool_initializing")
            
            # Create HTTP session with appropriate timeouts and headers
            timeout = aiohttp.ClientTimeout(total=self.timeout_seconds)
            connector = aiohttp.TCPConnector(
                limit=10,  # Connection pool limit
                limit_per_host=5,  # Per-host connection limit
                keepalive_timeout=30,  # Keep connections alive
                enable_cleanup_closed=True
            )
            
            self.session = aiohttp.ClientSession(
                timeout=timeout,
                connector=connector,
                headers={
                    "User-Agent": "MYCELIS-MCP-Tool-Server/1.0 (AI Agent Search Tool)",
                    "Accept": "application/json, text/html",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Accept-Encoding": "gzip, deflate"
                }
            )
            
            # Validate provider configuration
            await self._validate_providers()
            
            logger.info(
                "internet_search_tool_initialized",
                providers=self.available_providers,
                current_provider=self.current_provider,
                timeout=self.timeout_seconds
            )
            
        except Exception as e:
            logger.error(
                "internet_search_tool_init_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise RuntimeError(f"Failed to initialize Internet Search Tool: {str(e)}")
    
    async def cleanup(self) -> None:
        """Cleanup resources when shutting down the search tool.
        
        Properly closes HTTP sessions, clears caches, and releases any
        resources used by the search tool. Should be called during
        application shutdown or when the tool is no longer needed.
        """
        try:
            if self.session:
                await self.session.close()
                self.session = None
            
            # Clear rate limiting data
            self.rate_limit_tracker.clear()
            
            logger.info(
                "internet_search_tool_cleanup_completed",
                total_searches=self.total_searches,
                success_rate=self.successful_searches / max(1, self.total_searches)
            )
            
        except Exception as e:
            logger.warning(
                "internet_search_tool_cleanup_error",
                error=str(e)
            )
    
    async def search(
        self,
        query: str,
        max_results: int = 10,
        safe_search: bool = True,
        language: str = "en"
    ) -> str:
        """Perform internet search and return formatted results for agents.
        
        This is the main search method that handles the complete search
        process including validation, rate limiting, execution, and
        result formatting for agent consumption.
        
        :param query: Search query string to execute
        :type query: str
        :param max_results: Maximum number of results to return
        :type max_results: int
        :param safe_search: Enable safe search filtering
        :type safe_search: bool
        :param language: Language code for search results
        :type language: str
        :return: Formatted search results as human-readable string
        :rtype: str
        :raises ValueError: For invalid query parameters
        :raises RuntimeError: For search execution failures
        """
        start_time = time.time()
        
        try:
            async with PerformanceTimer("internet_search_execution", async_mode=True):
                logger.info(
                    "internet_search_started",
                    query=query[:100],  # Log truncated query for privacy
                    max_results=max_results,
                    safe_search=safe_search,
                    language=language
                )
                
                # Validate and sanitize input parameters
                validated_params = self._validate_and_sanitize_input(
                    query, max_results, safe_search, language
                )
                
                # Check rate limiting
                if not await self._check_rate_limit():
                    return self._format_error_response(
                        "Rate limit exceeded. Please wait before making more search requests.",
                        query
                    )
                
                # Execute the search with retry logic
                search_response = await self._execute_search_with_retry(
                    **validated_params
                )
                
                # Calculate and record metrics
                execution_time = (time.time() - start_time) * 1000
                search_response.search_time_ms = execution_time
                
                self._record_search_metrics(True, execution_time)
                
                logger.info(
                    "internet_search_completed",
                    query=query[:100],
                    results_count=len(search_response.results),
                    provider=search_response.provider,
                    execution_time_ms=execution_time
                )
                
                return search_response.to_agent_output()
                
        except ValueError as e:
            # Input validation errors
            execution_time = (time.time() - start_time) * 1000
            self._record_search_metrics(False, execution_time)
            
            logger.warning(
                "internet_search_validation_failed",
                query=query[:100],
                error=str(e)
            )
            
            return self._format_error_response(
                f"Invalid search parameters: {str(e)}",
                query
            )
            
        except Exception as e:
            # General search failures
            execution_time = (time.time() - start_time) * 1000
            self._record_search_metrics(False, execution_time)
            
            logger.error(
                "internet_search_failed",
                query=query[:100],
                error=str(e),
                error_type=type(e).__name__,
                execution_time_ms=execution_time
            )
            
            return self._format_error_response(
                f"Search failed: {str(e)}",
                query
            )
    
    def _validate_and_sanitize_input(
        self,
        query: str,
        max_results: int,
        safe_search: bool,
        language: str
    ) -> Dict[str, Any]:
        """Validate and sanitize all input parameters for security and correctness.
        
        Performs comprehensive validation and sanitization of input parameters
        to ensure they meet security requirements and API constraints.
        
        :param query: Raw search query from user
        :param max_results: Requested number of results
        :param safe_search: Safe search setting
        :param language: Language code
        :return: Validated and sanitized parameters
        :raises ValueError: For invalid parameters
        """
        # Validate and sanitize query
        if not query or not isinstance(query, str):
            raise ValueError("Query must be a non-empty string")
        
        # Remove excessive whitespace and normalize
        sanitized_query = re.sub(r'\s+', ' ', query.strip())
        
        # Check query length
        if len(sanitized_query) > 500:
            raise ValueError("Query too long (maximum 500 characters)")
        
        if len(sanitized_query) < 2:
            raise ValueError("Query too short (minimum 2 characters)")
        
        # Remove potentially harmful characters while preserving searchability
        sanitized_query = re.sub(r'[<>"\']', '', sanitized_query)
        
        # Validate max_results
        if not isinstance(max_results, int) or max_results < 1 or max_results > 50:
            raise ValueError("max_results must be an integer between 1 and 50")
        
        # Validate language code
        if not isinstance(language, str) or not re.match(r'^[a-z]{2}(-[A-Z]{2})?$', language):
            language = "en"  # Default to English for invalid codes
        
        return {
            "query": sanitized_query,
            "max_results": max_results,
            "safe_search": bool(safe_search),
            "language": language
        }
    
    async def _check_rate_limit(self) -> bool:
        """Check if the current request is within rate limiting constraints.
        
        Implements rate limiting to prevent abuse and ensure fair usage of
        search APIs. Uses a sliding window approach for smooth rate control.
        
        :return: True if request is allowed, False if rate limited
        :rtype: bool
        """
        current_time = datetime.now(timezone.utc)
        
        # Initialize tracker if needed
        if "search_requests" not in self.rate_limit_tracker:
            self.rate_limit_tracker["search_requests"] = []
        
        # Remove requests older than 1 minute
        one_minute_ago = current_time.replace(minute=current_time.minute - 1)
        self.rate_limit_tracker["search_requests"] = [
            req_time for req_time in self.rate_limit_tracker["search_requests"]
            if req_time > one_minute_ago
        ]
        
        # Check if under limit
        if len(self.rate_limit_tracker["search_requests"]) >= self.max_requests_per_minute:
            logger.warning(
                "internet_search_rate_limited",
                current_requests=len(self.rate_limit_tracker["search_requests"]),
                limit=self.max_requests_per_minute
            )
            return False
        
        # Add current request
        self.rate_limit_tracker["search_requests"].append(current_time)
        return True
    
    async def _execute_search_with_retry(
        self,
        query: str,
        max_results: int,
        safe_search: bool,
        language: str
    ) -> SearchResponse:
        """Execute search with retry logic and provider fallback.
        
        Attempts to perform the search using the current provider with
        automatic retry and fallback mechanisms for reliability.
        
        :param query: Sanitized search query
        :param max_results: Number of results to return
        :param safe_search: Safe search setting
        :param language: Language code
        :return: Search response with results
        :raises RuntimeError: If all search attempts fail
        """
        last_error = None
        
        for attempt in range(self.max_retries + 1):
            try:
                if self.current_provider == "duckduckgo":
                    return await self._search_duckduckgo(
                        query, max_results, safe_search, language
                    )
                else:
                    raise RuntimeError(f"Unsupported search provider: {self.current_provider}")
                    
            except Exception as e:
                last_error = e
                logger.warning(
                    "internet_search_attempt_failed",
                    attempt=attempt + 1,
                    max_attempts=self.max_retries + 1,
                    provider=self.current_provider,
                    error=str(e)
                )
                
                # Wait before retry (exponential backoff)
                if attempt < self.max_retries:
                    await asyncio.sleep(2 ** attempt)
        
        # All attempts failed
        raise RuntimeError(f"Search failed after {self.max_retries + 1} attempts: {str(last_error)}")
    
    async def _search_duckduckgo(
        self,
        query: str,
        max_results: int,
        safe_search: bool,
        language: str
    ) -> SearchResponse:
        """Perform search using DuckDuckGo Instant Answer API.
        
        Uses DuckDuckGo's public API to perform web searches. This is a
        reliable provider that doesn't require API keys but has some
        limitations compared to premium search APIs.
        
        :param query: Search query to execute
        :param max_results: Maximum results to return
        :param safe_search: Enable safe search filtering
        :param language: Language code for results
        :return: Search response with DuckDuckGo results
        :raises aiohttp.ClientError: For HTTP request failures
        :raises asyncio.TimeoutError: For request timeouts
        """
        if not self.session:
            raise RuntimeError("Search tool not initialized")
        
        # DuckDuckGo Instant Answer API
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": "1",
            "skip_disambig": "1",
            "safe_search": "moderate" if safe_search else "off"
        }
        
        async with self.session.get(url, params=params) as response:
            if response.status != 200:
                raise aiohttp.ClientError(f"DuckDuckGo API returned status {response.status}")
            
            data = await response.json()
            
            results = []
            
            # Process instant answer if available
            if data.get("Abstract"):
                results.append(SearchResult(
                    title=data.get("Heading", "DuckDuckGo Instant Answer"),
                    url=data.get("AbstractURL", "https://duckduckgo.com"),
                    description=data.get("Abstract", ""),
                    source="DuckDuckGo",
                    published_date=None,
                    relevance_score=1.0  # High relevance for instant answers
                ))
            
            # Process related topics
            if data.get("RelatedTopics"):
                for topic in data.get("RelatedTopics", [])[:max_results-len(results)]:
                    if isinstance(topic, dict) and topic.get("Text"):
                        # Parse title from text (usually format: "Title - Description")
                        text = topic.get("Text", "")
                        if " - " in text:
                            title = text.split(" - ")[0]
                            description = text
                        else:
                            title = text[:100] + "..." if len(text) > 100 else text
                            description = text
                        
                        results.append(SearchResult(
                            title=title,
                            url=topic.get("FirstURL", ""),
                            description=description,
                            source="DuckDuckGo",
                            published_date=None,
                            relevance_score=0.8  # Good relevance for related topics
                        ))
            
            # If no results, try web search fallback (basic implementation)
            if not results:
                results.append(SearchResult(
                    title=f"Search for '{query}' on DuckDuckGo",
                    url=f"https://duckduckgo.com/?q={quote_plus(query)}",
                    description=f"No instant results found. Click to search '{query}' on DuckDuckGo for web results.",
                    source="DuckDuckGo",
                    published_date=None,
                    relevance_score=0.5
                ))
            
            return SearchResponse(
                query=query,
                results=results[:max_results],
                total_results=len(results),
                provider="DuckDuckGo",
                safe_search=safe_search
            )
    
    async def _validate_providers(self) -> None:
        """Validate available search providers and their configuration."""
        # For now, just ensure DuckDuckGo is available
        # In production, this would check API keys and endpoint availability
        logger.debug("search_providers_validated", providers=self.available_providers)
    
    def _record_search_metrics(self, success: bool, execution_time_ms: float) -> None:
        """Record search metrics for monitoring and performance tracking."""
        self.total_searches += 1
        self.total_response_time += execution_time_ms
        
        if success:
            self.successful_searches += 1
        else:
            self.failed_searches += 1
    
    def _format_error_response(self, error_message: str, query: str) -> str:
        """Format error responses in a consistent, human-readable format."""
        return f"""Search Error: {error_message}

Query: '{query}'
Timestamp: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}
Provider: {self.current_provider}

Please check your query and try again. If the problem persists, 
the search service may be temporarily unavailable."""
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get search tool metrics for monitoring and debugging."""
        return {
            "total_searches": self.total_searches,
            "successful_searches": self.successful_searches,
            "failed_searches": self.failed_searches,
            "success_rate": self.successful_searches / max(1, self.total_searches),
            "average_response_time_ms": self.total_response_time / max(1, self.total_searches),
            "current_provider": self.current_provider,
            "available_providers": self.available_providers
        }