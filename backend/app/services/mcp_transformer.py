"""
MCP Transformer - Format Conversion for External API Integration.

This module handles bidirectional transformation between MCP Document format
and external AI provider API formats (Anthropic, OpenAI, etc.), maintaining
architectural compliance with focused transformation responsibilities.
"""

from datetime import datetime
from typing import Dict, Any, List

from app.core.logging import get_logger

logger = get_logger(__name__)


class MCPTransformer:
    """Format transformer for MCP Documents and external APIs.

    This component handles all format conversion operations between internal
    MCP Document structure and external AI provider API formats. It maintains
    architectural compliance by focusing solely on transformation logic
    without handling API communication or credential management.

    Core Responsibilities:
    1. MCP Document to external API format conversion
    2. External API response to MCP format conversion
    3. Provider-specific format handling (Anthropic, OpenAI)
    4. Message structure validation and normalization
    5. Content preservation during transformation

    Architecture:
    - Single responsibility: format transformation only
    - Provider-agnostic transformation interface
    - Bidirectional conversion support
    - Content integrity preservation
    """

    def __init__(self):
        """Initialize the MCP Transformer."""
        self.transformations_performed = 0
        self.supported_providers = ["anthropic", "openai"]

    async def initialize(self) -> None:
        """Initialize the transformer component."""
        logger.info("mcp_transformer_initialized",
                   supported_providers=self.supported_providers)

    async def mcp_to_external(self, mcp_document: Dict[str, Any],
                            provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Transform MCP Document to external API format.

        Converts internal MCP Document structure to the specific format
        required by the target external AI provider.

        :param mcp_document: MCP Document to transform
        :param provider_info: Provider configuration and metadata
        :return: External API request format
        """
        try:
            provider_type = provider_info.get("provider_type")

            if provider_type == "anthropic":
                result = await self._mcp_to_anthropic(mcp_document, provider_info)
            elif provider_type == "openai":
                result = await self._mcp_to_openai(mcp_document, provider_info)
            else:
                raise ValueError(f"Unsupported provider: {provider_type}")

            self.transformations_performed += 1
            logger.debug("mcp_to_external_transformation_completed",
                        provider_type=provider_type)

            return result

        except Exception as e:
            logger.error("mcp_to_external_transformation_failed",
                        provider_type=provider_info.get("provider_type"),
                        error=str(e))
            raise

    async def external_to_mcp(self, api_response: Dict[str, Any],
                            original_request: Dict[str, Any],
                            provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Transform external API response back to MCP format.

        Converts external provider response to MCP Document turn format
        for integration with internal agent workflows.

        :param api_response: External API response
        :param original_request: Original MCP request
        :param provider_info: Provider configuration
        :return: MCP Document with new assistant turn
        """
        try:
            provider_type = provider_info.get("provider_type")

            if provider_type == "anthropic":
                result = await self._anthropic_to_mcp(api_response, original_request)
            elif provider_type == "openai":
                result = await self._openai_to_mcp(api_response, original_request)
            else:
                raise ValueError(f"Unsupported provider: {provider_type}")

            self.transformations_performed += 1
            logger.debug("external_to_mcp_transformation_completed",
                        provider_type=provider_type)

            return result

        except Exception as e:
            logger.error("external_to_mcp_transformation_failed",
                        provider_type=provider_info.get("provider_type"),
                        error=str(e))
            raise

    async def _mcp_to_anthropic(self, mcp_document: Dict[str, Any],
                              provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Transform MCP Document to Anthropic Messages API format."""
        messages = []
        turns = mcp_document.get("turns", [])

        # Convert MCP turns to Anthropic messages
        for turn in turns:
            role = turn.get("role")
            content = turn.get("content")

            if role == "user":
                messages.append({
                    "role": "user",
                    "content": content if isinstance(content, str) else str(content)
                })
            elif role == "assistant":
                messages.append({
                    "role": "assistant",
                    "content": content if isinstance(content, str) else str(content)
                })

        # Extract system prompt
        system_prompt = "You are a helpful AI assistant."
        if "persona" in mcp_document:
            system_prompt = mcp_document["persona"].get("system_prompt", system_prompt)

        return {
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 4096,
            "system": system_prompt,
            "messages": messages,
            "temperature": 0.7
        }

    async def _mcp_to_openai(self, mcp_document: Dict[str, Any],
                           provider_info: Dict[str, Any]) -> Dict[str, Any]:
        """Transform MCP Document to OpenAI Chat API format."""
        messages = []

        # Add system message if available
        if "persona" in mcp_document:
            system_prompt = mcp_document["persona"].get("system_prompt")
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })

        # Convert MCP turns to OpenAI messages
        turns = mcp_document.get("turns", [])
        for turn in turns:
            if turn["role"] in ["user", "assistant"]:
                messages.append({
                    "role": turn["role"],
                    "content": turn["content"]
                })

        return {
            "model": "gpt-4",
            "messages": messages,
            "max_tokens": 4096,
            "temperature": 0.7
        }

    async def _anthropic_to_mcp(self, api_response: Dict[str, Any],
                              original_request: Dict[str, Any]) -> Dict[str, Any]:
        """Transform Anthropic API response to MCP turn format."""
        content_blocks = api_response.get("content", [])

        if content_blocks and len(content_blocks) > 0:
            first_block = content_blocks[0]
            if first_block.get("type") == "text":
                content = first_block.get("text", "")
            else:
                content = "Response received but content format not recognized."
        else:
            content = "Empty response from Anthropic API."

        # Create assistant turn
        assistant_turn = {
            "role": "assistant",
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": {
                "provider": "anthropic",
                "model": api_response.get("model", "unknown"),
                "external_id": api_response.get("id"),
                "usage": api_response.get("usage", {})
            }
        }

        return {
            "turn": assistant_turn,
            "tokens_used": api_response.get("usage", {}).get("output_tokens", 0)
        }

    async def _openai_to_mcp(self, api_response: Dict[str, Any],
                           original_request: Dict[str, Any]) -> Dict[str, Any]:
        """Transform OpenAI API response to MCP turn format."""
        choices = api_response.get("choices", [])

        if choices and len(choices) > 0:
            message = choices[0].get("message", {})
            content = message.get("content", "")
        else:
            content = "Empty response from OpenAI API."

        # Create assistant turn
        assistant_turn = {
            "role": "assistant",
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": {
                "provider": "openai",
                "model": api_response.get("model", "unknown"),
                "external_id": api_response.get("id"),
                "usage": api_response.get("usage", {})
            }
        }

        return {
            "turn": assistant_turn,
            "tokens_used": api_response.get("usage", {}).get("total_tokens", 0)
        }

    def get_status(self) -> dict:
        """Get transformer status information."""
        return {
            "component": "mcp_transformer",
            "transformations_performed": self.transformations_performed,
            "supported_providers": self.supported_providers
        }