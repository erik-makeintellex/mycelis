"""
Unit Tests for Internet Search Tool.

This module contains comprehensive unit tests for the internet search tool
including parameter validation, security controls, result formatting,
error handling, and performance characteristics.

The tests cover both the tool function interface and the underlying
InternetSearchTool class to ensure reliability and security compliance.
"""

import pytest
import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timezone

# Test imports
from tools.internet_search import (
    internet_search,
    InternetSearchTool,
    SearchResult,
    SearchResponse
)


class TestSearchModels:
    """Test the Pydantic models used for search functionality."""
    
    def test_search_result_creation(self):
        """Test SearchResult model creation and validation."""
        result = SearchResult(
            title="Test Title",
            url="https://example.com",
            description="Test description",
            source="Test Source"
        )
        
        assert result.title == "Test Title"
        assert result.url == "https://example.com"
        assert result.description == "Test description"
        assert result.source == "Test Source"
    
    def test_search_result_url_validation(self):
        """Test URL validation in SearchResult."""
        # Valid URLs should pass
        valid_urls = [
            "https://example.com",
            "http://test.org",
            "https://subdomain.example.com/path?query=value"
        ]
        
        for url in valid_urls:
            result = SearchResult(
                title="Test",
                url=url,
                description="Test"
            )
            assert result.url == url
        
        # Invalid URLs should raise ValueError
        invalid_urls = [
            "ftp://example.com",
            "javascript:alert('xss')",
            "not-a-url",
            ""
        ]
        
        for url in invalid_urls:
            with pytest.raises(ValueError):
                SearchResult(
                    title="Test",
                    url=url,
                    description="Test"
                )
    
    def test_search_response_creation(self):
        """Test SearchResponse model creation."""
        results = [
            SearchResult(
                title="Result 1",
                url="https://example1.com",
                description="First result"
            ),
            SearchResult(
                title="Result 2", 
                url="https://example2.com",
                description="Second result"
            )
        ]
        
        response = SearchResponse(
            query="test query",
            results=results,
            total_results=2,
            provider="TestProvider"
        )
        
        assert response.query == "test query"
        assert len(response.results) == 2
        assert response.total_results == 2
        assert response.provider == "TestProvider"
        assert response.safe_search is True  # Default value
    
    def test_search_response_to_agent_output_with_results(self):
        """Test SearchResponse formatting with results."""
        results = [
            SearchResult(
                title="Python Tutorial",
                url="https://python.org/tutorial",
                description="Official Python tutorial for beginners",
                source="Python.org"
            )
        ]
        
        response = SearchResponse(
            query="Python programming",
            results=results,
            total_results=1,
            search_time_ms=123.45,
            provider="TestProvider"
        )
        
        output = response.to_agent_output()
        
        # Check key components are present
        assert "Search Results: 1 results found" in output
        assert "Query: 'Python programming'" in output
        assert "Provider: TestProvider" in output
        assert "Search Time: 123.45ms" in output
        assert "1. Python Tutorial" in output
        assert "URL: https://python.org/tutorial" in output
        assert "Description: Official Python tutorial for beginners" in output
        assert "Source: Python.org" in output
    
    def test_search_response_to_agent_output_no_results(self):
        """Test SearchResponse formatting with no results."""
        response = SearchResponse(
            query="nonexistent query",
            results=[],
            total_results=0,
            provider="TestProvider"
        )
        
        output = response.to_agent_output()
        
        assert "No results found" in output
        assert "Query: 'nonexistent query'" in output
        assert "Consider:" in output
        assert "different keywords" in output


class TestInternetSearchTool:
    """Test the InternetSearchTool class functionality."""
    
    @pytest.fixture
    async def search_tool(self):
        """Create a search tool instance for testing."""
        tool = InternetSearchTool()
        await tool.initialize()
        yield tool
        await tool.cleanup()
    
    @pytest.mark.asyncio
    async def test_tool_initialization(self):
        """Test tool initialization and cleanup."""
        tool = InternetSearchTool()
        
        # Test initialization
        await tool.initialize()
        assert tool.session is not None
        assert tool.available_providers == ["duckduckgo"]
        assert tool.current_provider == "duckduckgo"
        
        # Test cleanup
        await tool.cleanup()
        assert tool.session is None
    
    @pytest.mark.asyncio
    async def test_input_validation_and_sanitization(self, search_tool):
        """Test input parameter validation and sanitization."""
        # Test valid inputs
        valid_params = search_tool._validate_and_sanitize_input(
            query="Python programming",
            max_results=10,
            safe_search=True,
            language="en"
        )
        
        assert valid_params["query"] == "Python programming"
        assert valid_params["max_results"] == 10
        assert valid_params["safe_search"] is True
        assert valid_params["language"] == "en"
        
        # Test query sanitization
        sanitized = search_tool._validate_and_sanitize_input(
            query="  test   query  with   spaces  ",
            max_results=5,
            safe_search=False,
            language="en"
        )
        assert sanitized["query"] == "test query with spaces"
        
        # Test harmful character removal
        sanitized = search_tool._validate_and_sanitize_input(
            query="<script>alert('xss')</script> safe query",
            max_results=5,
            safe_search=True,
            language="en"
        )
        assert "<script>" not in sanitized["query"]
        assert "safe query" in sanitized["query"]
    
    @pytest.mark.asyncio
    async def test_input_validation_errors(self, search_tool):
        """Test input validation error cases."""
        # Empty query
        with pytest.raises(ValueError, match="non-empty string"):
            search_tool._validate_and_sanitize_input("", 10, True, "en")
        
        # Query too long
        with pytest.raises(ValueError, match="too long"):
            search_tool._validate_and_sanitize_input("x" * 501, 10, True, "en")
        
        # Query too short
        with pytest.raises(ValueError, match="too short"):
            search_tool._validate_and_sanitize_input("x", 10, True, "en")
        
        # Invalid max_results
        with pytest.raises(ValueError, match="between 1 and 50"):
            search_tool._validate_and_sanitize_input("test", 0, True, "en")
        
        with pytest.raises(ValueError, match="between 1 and 50"):
            search_tool._validate_and_sanitize_input("test", 51, True, "en")
    
    @pytest.mark.asyncio
    async def test_rate_limiting(self, search_tool):
        """Test rate limiting functionality."""
        # First request should pass
        assert await search_tool._check_rate_limit() is True
        
        # Simulate many requests to trigger rate limiting
        for _ in range(search_tool.max_requests_per_minute):
            await search_tool._check_rate_limit()
        
        # Next request should be rate limited
        assert await search_tool._check_rate_limit() is False
    
    @pytest.mark.asyncio
    @patch('aiohttp.ClientSession.get')
    async def test_duckduckgo_search_success(self, mock_get, search_tool):
        """Test successful DuckDuckGo search."""
        # Mock successful API response
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "Abstract": "Python is a programming language",
            "AbstractURL": "https://python.org",
            "Heading": "Python Programming",
            "RelatedTopics": [
                {
                    "Text": "Python Tutorial - Learn Python programming",
                    "FirstURL": "https://python.org/tutorial"
                }
            ]
        })
        
        mock_get.return_value.__aenter__.return_value = mock_response
        
        result = await search_tool._search_duckduckgo(
            query="Python programming",
            max_results=10,
            safe_search=True,
            language="en"
        )
        
        assert result.query == "Python programming"
        assert result.provider == "DuckDuckGo"
        assert result.safe_search is True
        assert len(result.results) >= 1
        assert result.results[0].title == "Python Programming"
        assert result.results[0].url == "https://python.org"
    
    @pytest.mark.asyncio
    @patch('aiohttp.ClientSession.get')
    async def test_duckduckgo_search_http_error(self, mock_get, search_tool):
        """Test DuckDuckGo search with HTTP error."""
        # Mock HTTP error response
        mock_response = AsyncMock()
        mock_response.status = 500
        
        mock_get.return_value.__aenter__.return_value = mock_response
        
        with pytest.raises(Exception):
            await search_tool._search_duckduckgo(
                query="test query",
                max_results=10,
                safe_search=True,
                language="en"
            )
    
    @pytest.mark.asyncio
    async def test_metrics_recording(self, search_tool):
        """Test search metrics recording."""
        initial_total = search_tool.total_searches
        initial_successful = search_tool.successful_searches
        initial_failed = search_tool.failed_searches
        
        # Record successful search
        search_tool._record_search_metrics(True, 150.0)
        assert search_tool.total_searches == initial_total + 1
        assert search_tool.successful_searches == initial_successful + 1
        assert search_tool.failed_searches == initial_failed
        
        # Record failed search
        search_tool._record_search_metrics(False, 50.0)
        assert search_tool.total_searches == initial_total + 2
        assert search_tool.successful_searches == initial_successful + 1
        assert search_tool.failed_searches == initial_failed + 1
        
        # Test metrics output
        metrics = search_tool.get_metrics()
        assert metrics["total_searches"] == initial_total + 2
        assert metrics["successful_searches"] == initial_successful + 1
        assert metrics["failed_searches"] == initial_failed + 1
        assert "success_rate" in metrics
        assert "average_response_time_ms" in metrics
    
    @pytest.mark.asyncio
    async def test_error_response_formatting(self, search_tool):
        """Test error response formatting."""
        error_msg = "Test error message"
        query = "test query"
        
        formatted = search_tool._format_error_response(error_msg, query)
        
        assert "Search Error: Test error message" in formatted
        assert "Query: 'test query'" in formatted
        assert "Timestamp:" in formatted
        assert "Provider: duckduckgo" in formatted
        assert "Please check your query" in formatted


class TestInternetSearchFunction:
    """Test the main internet_search function interface."""
    
    @pytest.mark.asyncio
    @patch('tools.internet_search.InternetSearchTool')
    async def test_successful_search(self, mock_tool_class):
        """Test successful search through main function interface."""
        # Mock the tool instance and its methods
        mock_tool = AsyncMock()
        mock_tool.search.return_value = "Mock search results"
        mock_tool_class.return_value = mock_tool
        
        result = await internet_search("Python programming", max_results=5)
        
        # Verify tool was created and methods called
        mock_tool_class.assert_called_once()
        mock_tool.initialize.assert_called_once()
        mock_tool.search.assert_called_once_with(
            query="Python programming",
            max_results=5,
            safe_search=True,
            language="en"
        )
        mock_tool.cleanup.assert_called_once()
        
        assert result == "Mock search results"
    
    @pytest.mark.asyncio
    @patch('tools.internet_search.InternetSearchTool')
    async def test_search_with_validation_error(self, mock_tool_class):
        """Test search function with validation error."""
        # Mock tool to raise ValueError
        mock_tool = AsyncMock()
        mock_tool.search.side_effect = ValueError("Invalid query")
        mock_tool_class.return_value = mock_tool
        
        result = await internet_search("")  # Empty query should cause error
        
        assert "Search Error: Invalid parameters" in result
        assert "Invalid query" in result
        mock_tool.cleanup.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('tools.internet_search.InternetSearchTool')
    async def test_search_with_unexpected_error(self, mock_tool_class):
        """Test search function with unexpected error."""
        # Mock tool to raise unexpected error
        mock_tool = AsyncMock()
        mock_tool.search.side_effect = RuntimeError("Unexpected error")
        mock_tool_class.return_value = mock_tool
        
        result = await internet_search("test query")
        
        assert "Search Error: An unexpected error occurred" in result
        assert "Unexpected error" in result
        mock_tool.cleanup.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('tools.internet_search.InternetSearchTool')
    async def test_cleanup_on_exception(self, mock_tool_class):
        """Test that cleanup is called even when search fails."""
        # Mock tool initialization to fail
        mock_tool = AsyncMock()
        mock_tool.initialize.side_effect = RuntimeError("Init failed")
        mock_tool_class.return_value = mock_tool
        
        result = await internet_search("test query")
        
        # Cleanup should still be called despite initialization failure
        mock_tool.cleanup.assert_called_once()
        assert "Search Error" in result
    
    @pytest.mark.asyncio
    async def test_parameter_defaults(self):
        """Test that function uses correct default parameters."""
        with patch('tools.internet_search.InternetSearchTool') as mock_tool_class:
            mock_tool = AsyncMock()
            mock_tool.search.return_value = "Mock results"
            mock_tool_class.return_value = mock_tool
            
            await internet_search("test query")
            
            # Check that default parameters were used
            mock_tool.search.assert_called_once_with(
                query="test query",
                max_results=10,  # Default
                safe_search=True,  # Default
                language="en"  # Default
            )
    
    @pytest.mark.asyncio
    async def test_parameter_override(self):
        """Test that function parameters can be overridden."""
        with patch('tools.internet_search.InternetSearchTool') as mock_tool_class:
            mock_tool = AsyncMock()
            mock_tool.search.return_value = "Mock results"
            mock_tool_class.return_value = mock_tool
            
            await internet_search(
                query="custom query",
                max_results=20,
                safe_search=False,
                language="es"
            )
            
            # Check that custom parameters were used
            mock_tool.search.assert_called_once_with(
                query="custom query",
                max_results=20,
                safe_search=False,
                language="es"
            )


class TestSearchIntegration:
    """Integration tests for search functionality."""
    
    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_end_to_end_search_flow(self):
        """Test complete search flow from input to output."""
        # This test would normally use a test search provider
        # For now, we'll test with mocked responses
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            # Mock DuckDuckGo API response
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={
                "Abstract": "Python is a high-level programming language",
                "AbstractURL": "https://python.org",
                "Heading": "Python Programming Language",
                "RelatedTopics": []
            })
            mock_get.return_value.__aenter__.return_value = mock_response
            
            result = await internet_search("Python programming")
            
            # Verify we get properly formatted output
            assert "Search Results:" in result
            assert "Python Programming Language" in result
            assert "https://python.org" in result
            assert "Provider: DuckDuckGo" in result
    
    @pytest.mark.asyncio
    @pytest.mark.performance
    async def test_search_performance(self):
        """Test search performance characteristics."""
        with patch('tools.internet_search.InternetSearchTool.search') as mock_search:
            # Mock fast response
            mock_search.return_value = "Fast mock results"
            
            import time
            start_time = time.time()
            
            result = await internet_search("performance test")
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            # Should complete quickly with mocked response
            assert execution_time < 1.0  # Less than 1 second
            assert result == "Fast mock results"


# Test fixtures and utilities
@pytest.fixture
def sample_search_results():
    """Provide sample search results for testing."""
    return [
        SearchResult(
            title="Python Official Documentation",
            url="https://docs.python.org",
            description="The official Python documentation",
            source="Python.org"
        ),
        SearchResult(
            title="Python Tutorial",
            url="https://docs.python.org/tutorial",
            description="An introduction to Python programming",
            source="Python.org"
        )
    ]


@pytest.fixture
def sample_search_response(sample_search_results):
    """Provide sample search response for testing."""
    return SearchResponse(
        query="Python programming",
        results=sample_search_results,
        total_results=len(sample_search_results),
        search_time_ms=234.56,
        provider="TestProvider",
        safe_search=True
    )


# Configuration for pytest
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )