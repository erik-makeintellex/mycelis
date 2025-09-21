"""
Credential Manager - Secure API Key Management.

This module handles secure retrieval and management of external provider
credentials, including database access, encryption/decryption, and
credential validation for external AI provider integration.
"""

from typing import Dict, Any, Optional

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class CredentialManager:
    """Secure credential manager for external AI providers.

    This component manages secure storage, retrieval, and validation of
    API credentials for external AI providers. It maintains architectural
    compliance by focusing solely on credential management without handling
    API communication or transformation logic.

    Core Responsibilities:
    1. Secure credential retrieval from encrypted database storage
    2. Provider configuration management and validation
    3. API key decryption and security handling
    4. Provider availability and status checking
    5. Credential caching and performance optimization

    Architecture:
    - Single responsibility: credential management only
    - Secure database integration for encrypted storage
    - Provider-agnostic credential interface
    - Comprehensive security and validation features
    """

    def __init__(self):
        """Initialize the Credential Manager."""
        self.credentials_retrieved = 0
        self.cache_hits = 0
        self.cache_misses = 0

        # Credential cache for performance (in-memory, short-lived)
        self._credential_cache = {}
        self.cache_ttl_seconds = 300  # 5 minutes

    async def initialize(self) -> None:
        """Initialize the credential manager."""
        logger.info("credential_manager_initialized",
                   cache_ttl_seconds=self.cache_ttl_seconds)

    async def get_provider_info(self, provider_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve provider information and credentials.

        Securely retrieves provider configuration and decrypted API credentials
        from the database, with performance optimization through caching.

        :param provider_id: External provider identifier
        :return: Provider information including credentials
        """
        try:
            # Check cache first
            if provider_id in self._credential_cache:
                self.cache_hits += 1
                logger.debug("credential_cache_hit", provider_id=provider_id)
                return self._credential_cache[provider_id]

            self.cache_misses += 1

            # Retrieve from database (placeholder for actual implementation)
            provider_info = await self._retrieve_from_database(provider_id)

            if provider_info:
                # Cache the result
                self._credential_cache[provider_id] = provider_info
                self.credentials_retrieved += 1

                logger.debug("credential_retrieved",
                           provider_id=provider_id,
                           provider_type=provider_info.get("provider_type"))

            return provider_info

        except Exception as e:
            logger.error("credential_retrieval_failed",
                        provider_id=provider_id,
                        error=str(e))
            return None

    async def _retrieve_from_database(self, provider_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve provider credentials from database.

        This is a placeholder implementation that would integrate with
        the actual database and encryption system in production.

        :param provider_id: Provider identifier
        :return: Provider configuration with decrypted credentials
        """
        try:
            # For MVP/demo purposes, use environment-based configuration
            # In production, this would query the external_providers table
            # and decrypt the stored API keys

            if provider_id == "anthropic" and hasattr(settings, 'ANTHROPIC_API_KEY'):
                if settings.ANTHROPIC_API_KEY:
                    return {
                        "provider_id": provider_id,
                        "provider_type": "anthropic",
                        "name": "Anthropic Claude",
                        "api_key": settings.ANTHROPIC_API_KEY,
                        "api_endpoint": "https://api.anthropic.com/v1/messages",
                        "model_mapping": {
                            "claude-3-sonnet": "claude-3-sonnet-20240229",
                            "claude-3-haiku": "claude-3-haiku-20240307"
                        },
                        "is_active": True,
                        "max_tokens_default": 4000,
                        "timeout_seconds": 60
                    }

            elif provider_id == "openai" and hasattr(settings, 'OPENAI_API_KEY'):
                if settings.OPENAI_API_KEY:
                    return {
                        "provider_id": provider_id,
                        "provider_type": "openai",
                        "name": "OpenAI GPT",
                        "api_key": settings.OPENAI_API_KEY,
                        "api_endpoint": "https://api.openai.com/v1/chat/completions",
                        "model_mapping": {
                            "gpt-4": "gpt-4",
                            "gpt-3.5-turbo": "gpt-3.5-turbo"
                        },
                        "is_active": True,
                        "max_tokens_default": 4000,
                        "timeout_seconds": 60
                    }

            # Provider not configured or not found
            logger.warning("provider_not_configured", provider_id=provider_id)
            return None

        except Exception as e:
            logger.error("database_credential_retrieval_failed",
                        provider_id=provider_id,
                        error=str(e))
            return None

    async def validate_credentials(self, provider_info: Dict[str, Any]) -> bool:
        """Validate provider credentials and configuration.

        Performs basic validation of provider credentials without making
        actual API calls (for security and performance reasons).

        :param provider_info: Provider configuration to validate
        :return: True if credentials appear valid
        """
        try:
            required_fields = ["provider_type", "api_key", "api_endpoint"]

            for field in required_fields:
                if field not in provider_info or not provider_info[field]:
                    logger.warning("credential_validation_failed",
                                 missing_field=field,
                                 provider_id=provider_info.get("provider_id"))
                    return False

            # Basic API key format validation
            api_key = provider_info["api_key"]
            provider_type = provider_info["provider_type"]

            if provider_type == "anthropic":
                if not api_key.startswith("sk-ant-"):
                    logger.warning("invalid_anthropic_key_format")
                    return False

            elif provider_type == "openai":
                if not api_key.startswith("sk-"):
                    logger.warning("invalid_openai_key_format")
                    return False

            logger.debug("credential_validation_passed",
                        provider_id=provider_info.get("provider_id"))
            return True

        except Exception as e:
            logger.error("credential_validation_error", error=str(e))
            return False

    def clear_cache(self) -> None:
        """Clear the credential cache."""
        self._credential_cache.clear()
        logger.info("credential_cache_cleared")

    def get_status(self) -> dict:
        """Get credential manager status information."""
        return {
            "component": "credential_manager",
            "credentials_retrieved": self.credentials_retrieved,
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "cache_hit_rate": (
                self.cache_hits / (self.cache_hits + self.cache_misses) * 100
                if (self.cache_hits + self.cache_misses) > 0 else 0
            ),
            "cached_providers": len(self._credential_cache),
            "cache_ttl_seconds": self.cache_ttl_seconds
        }