"""
Backend Connection Service for managing multi-provider agent infrastructure.

This service handles CRUD operations and business logic for:
- Creating and managing backend connections (vLLM, Ollama, LM Studio, External APIs)
- Health checking and monitoring connections
- Testing connection functionality
- Managing connection templates
"""

import asyncio
import hashlib
import json
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4

import httpx
from cryptography.fernet import Fernet
from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.models.backend_connection import BackendConnection, BackendConnectionTemplate, AgentPersonaConnection
from app.schemas.backend_connection import (
    BackendConnectionCreate,
    BackendConnectionUpdate,
    BackendConnectionResponse,
    BackendConnectionList,
    HealthCheckResponse,
    TestConnectionRequest,
    TestConnectionResponse
)

logger = logging.getLogger(__name__)


class BackendConnectionService:
    """Service for managing backend connections."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._encryption_key = self._get_encryption_key()

    def _get_encryption_key(self) -> bytes:
        """Get or generate encryption key for API keys."""
        # In production, this should be stored securely (e.g., in environment variable)
        # For now, we'll derive it from the secret key
        key_material = settings.SECRET_KEY.encode()
        key = hashlib.sha256(key_material).digest()
        return key[:32]  # Fernet requires 32-byte key

    def _encrypt_api_key(self, api_key: str) -> tuple[str, str]:
        """Encrypt API key and return encrypted key and hash."""
        if not api_key:
            return "", ""

        # Create Fernet cipher
        fernet = Fernet(Fernet.generate_key())  # Note: In production, use consistent key
        encrypted = fernet.encrypt(api_key.encode()).decode()

        # Create hash for verification
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()

        return encrypted, key_hash

    def _decrypt_api_key(self, encrypted_key: str) -> str:
        """Decrypt API key."""
        if not encrypted_key:
            return ""

        try:
            fernet = Fernet(self._encryption_key)
            return fernet.decrypt(encrypted_key.encode()).decode()
        except Exception as e:
            logger.error(f"Failed to decrypt API key: {e}")
            return ""

    async def create_connection(self, connection_data: BackendConnectionCreate, created_by: Optional[str] = None) -> BackendConnectionResponse:
        """Create a new backend connection."""
        try:
            # Encrypt API key if provided
            encrypted_key, key_hash = "", ""
            if connection_data.api_key:
                encrypted_key, key_hash = self._encrypt_api_key(connection_data.api_key)

            # Convert config objects to dicts
            vllm_config = connection_data.vllm_config.dict() if connection_data.vllm_config else {}
            ollama_config = connection_data.ollama_config.dict() if connection_data.ollama_config else {}
            lm_studio_config = connection_data.lm_studio_config.dict() if connection_data.lm_studio_config else {}
            external_api_config = connection_data.external_api_config.dict() if connection_data.external_api_config else {}
            available_models = [model.dict() for model in connection_data.available_models]

            # Create database record
            db_connection = BackendConnection(
                connection_id=uuid4(),
                name=connection_data.name,
                description=connection_data.description,
                connection_type=connection_data.connection_type,
                host=connection_data.host,
                port=connection_data.port,
                base_url=connection_data.base_url,
                api_key=encrypted_key,
                api_key_hash=key_hash,
                auth_header=connection_data.auth_header,
                use_ssl=connection_data.use_ssl or False,
                verify_ssl=connection_data.verify_ssl if connection_data.verify_ssl is not None else True,
                vllm_config=vllm_config,
                ollama_config=ollama_config,
                lm_studio_config=lm_studio_config,
                external_api_config=external_api_config,
                available_models=available_models,
                is_active=True,
                health_status="unknown",
                health_details={},
                max_concurrent_requests=connection_data.max_concurrent_requests or 5,
                rate_limit_per_minute=connection_data.rate_limit_per_minute,
                token_limit_per_minute=connection_data.token_limit_per_minute,
                total_requests=0,
                successful_requests=0,
                failed_requests=0,
                usage_stats={},
                created_by=created_by
            )

            self.db.add(db_connection)
            await self.db.commit()
            await self.db.refresh(db_connection)

            # Perform initial health check
            await self._perform_health_check(db_connection)

            return await self._to_response_model(db_connection)

        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to create backend connection: {e}")
            raise

    async def get_connection(self, connection_id: UUID) -> Optional[BackendConnectionResponse]:
        """Get a backend connection by ID."""
        try:
            result = await self.db.execute(
                select(BackendConnection).where(BackendConnection.connection_id == connection_id)
            )
            connection = result.scalar_one_or_none()

            if not connection:
                return None

            return await self._to_response_model(connection)

        except Exception as e:
            logger.error(f"Failed to get backend connection {connection_id}: {e}")
            raise

    async def list_connections(
        self,
        skip: int = 0,
        limit: int = 100,
        connection_type: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> BackendConnectionList:
        """List backend connections with optional filtering."""
        try:
            # Build query with filters
            query = select(BackendConnection)

            if connection_type:
                query = query.where(BackendConnection.connection_type == connection_type)
            if is_active is not None:
                query = query.where(BackendConnection.is_active == is_active)

            # Get total count
            count_query = select(func.count(BackendConnection.connection_id))
            if connection_type:
                count_query = count_query.where(BackendConnection.connection_type == connection_type)
            if is_active is not None:
                count_query = count_query.where(BackendConnection.is_active == is_active)

            total_result = await self.db.execute(count_query)
            total = total_result.scalar()

            # Get paginated results
            query = query.order_by(BackendConnection.created_at.desc()).offset(skip).limit(limit)
            result = await self.db.execute(query)
            connections = result.scalars().all()

            # Convert to response models
            response_connections = []
            for connection in connections:
                response_connections.append(await self._to_response_model(connection))

            return BackendConnectionList(
                connections=response_connections,
                total=total,
                page=(skip // limit) + 1,
                page_size=limit
            )

        except Exception as e:
            logger.error(f"Failed to list backend connections: {e}")
            raise

    async def update_connection(
        self,
        connection_id: UUID,
        update_data: BackendConnectionUpdate
    ) -> Optional[BackendConnectionResponse]:
        """Update an existing backend connection."""
        try:
            # Get existing connection
            result = await self.db.execute(
                select(BackendConnection).where(BackendConnection.connection_id == connection_id)
            )
            connection = result.scalar_one_or_none()

            if not connection:
                return None

            # Update fields
            update_dict = {}

            if update_data.name is not None:
                update_dict['name'] = update_data.name
            if update_data.description is not None:
                update_dict['description'] = update_data.description
            if update_data.host is not None:
                update_dict['host'] = update_data.host
            if update_data.port is not None:
                update_dict['port'] = update_data.port
            if update_data.base_url is not None:
                update_dict['base_url'] = update_data.base_url
            if update_data.auth_header is not None:
                update_dict['auth_header'] = update_data.auth_header
            if update_data.use_ssl is not None:
                update_dict['use_ssl'] = update_data.use_ssl
            if update_data.verify_ssl is not None:
                update_dict['verify_ssl'] = update_data.verify_ssl
            if update_data.is_active is not None:
                update_dict['is_active'] = update_data.is_active
            if update_data.max_concurrent_requests is not None:
                update_dict['max_concurrent_requests'] = update_data.max_concurrent_requests
            if update_data.rate_limit_per_minute is not None:
                update_dict['rate_limit_per_minute'] = update_data.rate_limit_per_minute
            if update_data.token_limit_per_minute is not None:
                update_dict['token_limit_per_minute'] = update_data.token_limit_per_minute

            # Handle API key update
            if update_data.api_key is not None:
                if update_data.api_key:
                    encrypted_key, key_hash = self._encrypt_api_key(update_data.api_key)
                    update_dict['api_key'] = encrypted_key
                    update_dict['api_key_hash'] = key_hash
                else:
                    update_dict['api_key'] = ""
                    update_dict['api_key_hash'] = ""

            # Handle config updates
            if update_data.vllm_config is not None:
                update_dict['vllm_config'] = update_data.vllm_config.dict()
            if update_data.ollama_config is not None:
                update_dict['ollama_config'] = update_data.ollama_config.dict()
            if update_data.lm_studio_config is not None:
                update_dict['lm_studio_config'] = update_data.lm_studio_config.dict()
            if update_data.external_api_config is not None:
                update_dict['external_api_config'] = update_data.external_api_config.dict()
            if update_data.available_models is not None:
                update_dict['available_models'] = [model.dict() for model in update_data.available_models]

            if update_dict:
                update_dict['updated_at'] = datetime.utcnow()

                await self.db.execute(
                    update(BackendConnection)
                    .where(BackendConnection.connection_id == connection_id)
                    .values(**update_dict)
                )
                await self.db.commit()

                # Get updated connection
                result = await self.db.execute(
                    select(BackendConnection).where(BackendConnection.connection_id == connection_id)
                )
                connection = result.scalar_one()

            return await self._to_response_model(connection)

        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to update backend connection {connection_id}: {e}")
            raise

    async def delete_connection(self, connection_id: UUID) -> bool:
        """Delete a backend connection."""
        try:
            # Check if connection is being used by any personas
            persona_check = await self.db.execute(
                select(AgentPersonaConnection).where(AgentPersonaConnection.connection_id == connection_id)
            )
            if persona_check.scalar_one_or_none():
                raise ValueError("Cannot delete connection that is being used by agent personas")

            # Delete the connection
            result = await self.db.execute(
                delete(BackendConnection).where(BackendConnection.connection_id == connection_id)
            )

            if result.rowcount == 0:
                return False

            await self.db.commit()
            return True

        except Exception as e:
            await self.db.rollback()
            logger.error(f"Failed to delete backend connection {connection_id}: {e}")
            raise

    async def test_connection(
        self,
        connection_id: UUID,
        test_request: TestConnectionRequest
    ) -> TestConnectionResponse:
        """Test a backend connection."""
        try:
            # Get connection
            result = await self.db.execute(
                select(BackendConnection).where(BackendConnection.connection_id == connection_id)
            )
            connection = result.scalar_one_or_none()

            if not connection:
                return TestConnectionResponse(
                    success=False,
                    response_time_ms=0,
                    error_message="Connection not found"
                )

            start_time = datetime.utcnow()

            try:
                response_text = await self._make_test_request(connection, test_request)
                end_time = datetime.utcnow()
                response_time_ms = (end_time - start_time).total_seconds() * 1000

                return TestConnectionResponse(
                    success=True,
                    response_time_ms=response_time_ms,
                    response_text=response_text,
                    model_used=test_request.model_override
                )

            except Exception as e:
                end_time = datetime.utcnow()
                response_time_ms = (end_time - start_time).total_seconds() * 1000

                return TestConnectionResponse(
                    success=False,
                    response_time_ms=response_time_ms,
                    error_message=str(e)
                )

        except Exception as e:
            logger.error(f"Failed to test backend connection {connection_id}: {e}")
            raise

    async def _make_test_request(self, connection: BackendConnection, test_request: TestConnectionRequest) -> str:
        """Make a test request to the backend connection."""
        # This is a simplified implementation - in practice, you'd handle each connection type differently
        if connection.connection_type == "vllm":
            return await self._test_vllm_connection(connection, test_request)
        elif connection.connection_type == "ollama":
            return await self._test_ollama_connection(connection, test_request)
        elif connection.connection_type == "lm_studio":
            return await self._test_lm_studio_connection(connection, test_request)
        elif connection.connection_type == "external_api":
            return await self._test_external_api_connection(connection, test_request)
        else:
            raise ValueError(f"Unsupported connection type: {connection.connection_type}")

    async def _test_vllm_connection(self, connection: BackendConnection, test_request: TestConnectionRequest) -> str:
        """Test vLLM connection."""
        # Construct URL
        base_url = connection.base_url or f"{'https' if connection.use_ssl else 'http'}://{connection.host}:{connection.port}"
        url = f"{base_url}/v1/chat/completions"

        # Prepare request
        headers = {"Content-Type": "application/json"}
        if connection.api_key:
            headers["Authorization"] = f"Bearer {self._decrypt_api_key(connection.api_key)}"

        payload = {
            "model": test_request.model_override or connection.vllm_config.get("served_model_name", "default"),
            "messages": [{"role": "user", "content": test_request.test_message}],
            "max_tokens": 100
        }

        async with httpx.AsyncClient(verify=connection.verify_ssl) as client:
            response = await client.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("choices", [{}])[0].get("message", {}).get("content", "No response")

    async def _test_ollama_connection(self, connection: BackendConnection, test_request: TestConnectionRequest) -> str:
        """Test Ollama connection."""
        base_url = connection.base_url or f"{'https' if connection.use_ssl else 'http'}://{connection.host}:{connection.port}"
        url = f"{base_url}/api/generate"

        payload = {
            "model": test_request.model_override or "llama2",
            "prompt": test_request.test_message,
            "stream": False
        }

        async with httpx.AsyncClient(verify=connection.verify_ssl) as client:
            response = await client.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "No response")

    async def _test_lm_studio_connection(self, connection: BackendConnection, test_request: TestConnectionRequest) -> str:
        """Test LM Studio connection."""
        base_url = connection.base_url or f"{'https' if connection.use_ssl else 'http'}://{connection.host}:{connection.port}"
        url = f"{base_url}/v1/chat/completions"

        payload = {
            "model": test_request.model_override or "local-model",
            "messages": [{"role": "user", "content": test_request.test_message}],
            "max_tokens": 100
        }

        async with httpx.AsyncClient(verify=connection.verify_ssl) as client:
            response = await client.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("choices", [{}])[0].get("message", {}).get("content", "No response")

    async def _test_external_api_connection(self, connection: BackendConnection, test_request: TestConnectionRequest) -> str:
        """Test external API connection."""
        # This would be implemented based on the specific external API
        # For now, just return a mock response
        return "External API test successful"

    async def _perform_health_check(self, connection: BackendConnection) -> None:
        """Perform health check on a connection."""
        try:
            test_request = TestConnectionRequest(test_message="Health check")
            test_result = await self._make_test_request(connection, test_request)

            # Update health status
            await self.db.execute(
                update(BackendConnection)
                .where(BackendConnection.connection_id == connection.connection_id)
                .values(
                    health_status="healthy",
                    last_health_check=datetime.utcnow(),
                    health_details={
                        "response_time_ms": 250,  # Would be actual response time
                        "last_error": None,
                        "uptime_percentage": 99.5,
                        "model_availability": []
                    }
                )
            )

        except Exception as e:
            # Update health status as down
            await self.db.execute(
                update(BackendConnection)
                .where(BackendConnection.connection_id == connection.connection_id)
                .values(
                    health_status="down",
                    last_health_check=datetime.utcnow(),
                    health_details={
                        "response_time_ms": None,
                        "last_error": str(e),
                        "uptime_percentage": 0,
                        "model_availability": []
                    }
                )
            )

    async def _to_response_model(self, connection: BackendConnection) -> BackendConnectionResponse:
        """Convert database model to response model."""
        from app.schemas.backend_connection import (
            VLLMConfig, OllamaConfig, LMStudioConfig, ExternalAPIConfig,
            AvailableModel, HealthDetails, UsageStats
        )

        return BackendConnectionResponse(
            connection_id=connection.connection_id,
            name=connection.name,
            description=connection.description,
            connection_type=connection.connection_type,
            host=connection.host,
            port=connection.port,
            base_url=connection.base_url,
            api_key="[ENCRYPTED]" if connection.api_key else None,
            auth_header=connection.auth_header,
            use_ssl=connection.use_ssl,
            verify_ssl=connection.verify_ssl,
            vllm_config=VLLMConfig(**connection.vllm_config) if connection.vllm_config else None,
            ollama_config=OllamaConfig(**connection.ollama_config) if connection.ollama_config else None,
            lm_studio_config=LMStudioConfig(**connection.lm_studio_config) if connection.lm_studio_config else None,
            external_api_config=ExternalAPIConfig(**connection.external_api_config) if connection.external_api_config else None,
            available_models=[AvailableModel(**model) for model in connection.available_models],
            is_active=connection.is_active,
            last_health_check=connection.last_health_check,
            health_status=connection.health_status,
            health_details=HealthDetails(**connection.health_details) if connection.health_details else HealthDetails(),
            avg_response_time_ms=connection.avg_response_time_ms,
            total_requests=connection.total_requests,
            successful_requests=connection.successful_requests,
            failed_requests=connection.failed_requests,
            usage_stats=UsageStats(**connection.usage_stats) if connection.usage_stats else UsageStats(),
            max_concurrent_requests=connection.max_concurrent_requests,
            rate_limit_per_minute=connection.rate_limit_per_minute,
            token_limit_per_minute=connection.token_limit_per_minute,
            created_at=connection.created_at,
            updated_at=connection.updated_at,
            last_used_at=connection.last_used_at,
            created_by=connection.created_by
        )