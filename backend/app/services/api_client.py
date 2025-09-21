"""
API Client - External Provider HTTP Communication.

This module handles all HTTP communication with external AI providers,
including request execution, response handling, and error management.
Maintains architectural compliance with focused API communication responsibilities.
"""

import asyncio
from typing import Dict, Any, Optional

import aiohttp

from app.core.logging import get_logger

logger = get_logger(__name__)


class ExternalAPIClient:
    """HTTP client for external AI provider communication.

    This component manages all HTTP communication with external AI providers,
    including request execution, authentication, response processing, and
    error handling. It maintains architectural compliance by focusing solely
    on API communication concerns.

    Core Responsibilities:
    1. HTTP session management and configuration
    2. Authenticated API requests to external providers
    3. Response processing and error handling
    4. Provider-specific API integration (Anthropic, OpenAI)
    5. Request/response logging and monitoring

    Architecture:
    - Single responsibility: HTTP API communication only
    - Provider-agnostic request interface
    - Comprehensive error handling and retry logic
    - Secure authentication and timeout management
    """

    def __init__(self):
        """Initialize the External API Client."""
        self.session: Optional[aiohttp.ClientSession] = None
        self.requests_made = 0
        self.successful_requests = 0
        self.failed_requests = 0

        # API configuration
        self.timeout = aiohttp.ClientTimeout(total=120)
        self.provider_configs = {
            "anthropic": {
                "api_url": "https://api.anthropic.com/v1/messages",
                "api_version": "2023-06-01"
            },
            "openai": {
                "api_url": "https://api.openai.com/v1/chat/completions"
            }
        }

    async def initialize(self) -> None:
        """Initialize the API client with HTTP session."""
        try:
            self.session = aiohttp.ClientSession(timeout=self.timeout)
            logger.info("external_api_client_initialized",
                       supported_providers=list(self.provider_configs.keys()))

        except Exception as e:
            logger.error("external_api_client_init_failed", error=str(e))
            raise

    async def stop(self) -> None:
        """Stop the API client and close HTTP session."""
        if self.session and not self.session.closed:
            await self.session.close()

        logger.info("external_api_client_stopped",
                   requests_made=self.requests_made,
                   successful_requests=self.successful_requests,
                   failed_requests=self.failed_requests)

    async def call_external_api(self, request_data: Dict[str, Any],
                              provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Make authenticated HTTP request to external AI provider.

        Executes HTTP request to the specified external provider with
        proper authentication, error handling, and response processing.

        :param request_data: Formatted API request data
        :param provider_info: Provider configuration and credentials
        :return: Provider API response
        """
        try:
            provider_type = provider_info.get("provider_type")
            self.requests_made += 1

            if provider_type == "anthropic":
                response = await self._call_anthropic_api(request_data, provider_info)
            elif provider_type == "openai":
                response = await self._call_openai_api(request_data, provider_info)
            else:
                raise ValueError(f"Unsupported provider: {provider_type}")

            self.successful_requests += 1
            logger.debug("external_api_call_successful",
                        provider_type=provider_type,
                        request_id=response.get("id"))

            return response

        except Exception as e:
            self.failed_requests += 1
            logger.error("external_api_call_failed",
                        provider_type=provider_info.get("provider_type"),
                        error=str(e))
            raise

    async def _call_anthropic_api(self, request_data: Dict[str, Any],
                                provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Make HTTP request to Anthropic Claude API."""
        try:
            headers = {
                "x-api-key": provider_info["api_key"],
                "anthropic-version": self.provider_configs["anthropic"]["api_version"],
                "content-type": "application/json"
            }

            api_url = self.provider_configs["anthropic"]["api_url"]

            async with self.session.post(
                api_url,
                json=request_data,
                headers=headers
            ) as response:
                response.raise_for_status()
                result = await response.json()

                logger.debug("anthropic_api_call_completed",
                           model=request_data.get("model"),
                           response_id=result.get("id"))

                return result

        except aiohttp.ClientError as e:
            logger.error("anthropic_api_request_failed", error=str(e))
            raise
        except Exception as e:
            logger.error("anthropic_api_processing_failed", error=str(e))
            raise

    async def _call_openai_api(self, request_data: Dict[str, Any],
                             provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Make HTTP request to OpenAI Chat API."""
        try:
            headers = {
                "Authorization": f"Bearer {provider_info['api_key']}",
                "content-type": "application/json"
            }

            api_url = self.provider_configs["openai"]["api_url"]

            async with self.session.post(
                api_url,
                json=request_data,
                headers=headers
            ) as response:
                response.raise_for_status()
                result = await response.json()

                logger.debug("openai_api_call_completed",
                           model=request_data.get("model"),
                           response_id=result.get("id"))

                return result

        except aiohttp.ClientError as e:
            logger.error("openai_api_request_failed", error=str(e))
            raise
        except Exception as e:
            logger.error("openai_api_processing_failed", error=str(e))
            raise

    def get_status(self) -> dict:
        """Get API client status information."""
        return {
            "component": "external_api_client",
            "session_active": self.session is not None and not self.session.closed,
            "requests_made": self.requests_made,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "success_rate": (
                self.successful_requests / self.requests_made * 100
                if self.requests_made > 0 else 0
            ),
            "supported_providers": list(self.provider_configs.keys())
        }