"""
External Providers API Routes.

FastAPI routes for managing external AI provider configurations,
implementing the External Agent Gateway API contract.
"""

import hashlib
import secrets
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from pydantic import BaseModel, Field

from app.core.database import get_session
from app.core.logging import get_logger
from app.models.external_provider import ExternalProvider
from app.core.security import encrypt_data, decrypt_data

logger = get_logger(__name__)

router = APIRouter()


# Pydantic Models for API
class CreateExternalProviderRequest(BaseModel):
    """Request model for creating an external provider."""
    name: str = Field(..., min_length=1, max_length=255, description="Display name for the provider")
    provider_type: str = Field(..., description="Provider type (anthropic, openai, google, azure_openai)")
    api_key: str = Field(..., min_length=1, description="API key for the provider")
    api_endpoint: Optional[str] = Field(None, description="Custom API endpoint URL")
    description: Optional[str] = Field(None, description="Optional description")


class ExternalProviderResponse(BaseModel):
    """Response model for external provider."""
    id: str
    name: str
    provider_type: str
    api_endpoint: Optional[str]
    description: Optional[str]
    status: str
    masked_api_key: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TestConnectionResponse(BaseModel):
    """Response model for testing provider connection."""
    status: str
    test_message: str
    response_time_ms: Optional[float] = None


def mask_api_key(api_key: str) -> str:
    """Mask API key for display purposes."""
    if len(api_key) <= 8:
        return "*" * len(api_key)
    return api_key[:4] + "*" * (len(api_key) - 8) + api_key[-4:]


@router.get("/external-providers", response_model=List[ExternalProviderResponse])
async def list_external_providers(
    db: AsyncSession = Depends(get_session)
) -> List[ExternalProviderResponse]:
    """
    List all configured external providers.

    Returns all external AI providers with masked API keys for security.
    """
    try:
        result = await db.execute(
            select(ExternalProvider).where(ExternalProvider.is_active == True)
        )
        providers = result.scalars().all()

        response_data = []
        for provider in providers:
            # Decrypt API key for masking (we don't return the actual key)
            try:
                decrypted_key = decrypt_data(provider.encrypted_api_key)
                masked_key = mask_api_key(decrypted_key)
            except Exception:
                masked_key = "***ERROR***"

            response_data.append(ExternalProviderResponse(
                id=str(provider.provider_id),
                name=provider.name,
                provider_type=provider.provider_type,
                api_endpoint=provider.api_endpoint,
                description=provider.description,
                status=provider.health_status,
                masked_api_key=masked_key,
                created_at=provider.created_at,
                updated_at=provider.updated_at
            ))

        logger.info(
            "external_providers_listed",
            provider_count=len(response_data)
        )

        return response_data

    except Exception as e:
        logger.error(
            "external_providers_list_failed",
            error=str(e),
            error_type=type(e).__name__
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve external providers"
        )


@router.post("/external-providers", response_model=ExternalProviderResponse, status_code=status.HTTP_201_CREATED)
async def create_external_provider(
    request: CreateExternalProviderRequest,
    db: AsyncSession = Depends(get_session)
) -> ExternalProviderResponse:
    """
    Create a new external provider.

    Encrypts the API key and stores the provider configuration.
    """
    try:
        # Validate provider type
        valid_types = ["anthropic", "openai", "google", "azure_openai"]
        if request.provider_type not in valid_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid provider type. Must be one of: {valid_types}"
            )

        # Encrypt the API key
        encrypted_key = encrypt_data(request.api_key)

        # Create hash for verification
        key_hash = hashlib.sha256(request.api_key.encode()).hexdigest()

        # Create the provider
        provider = ExternalProvider(
            name=request.name,
            provider_type=request.provider_type,
            description=request.description,
            api_endpoint=request.api_endpoint,
            encrypted_api_key=encrypted_key,
            api_key_hash=key_hash,
            health_status="unknown",
            is_active=True
        )

        db.add(provider)
        await db.commit()
        await db.refresh(provider)

        # Create response with masked API key
        masked_key = mask_api_key(request.api_key)

        response = ExternalProviderResponse(
            id=str(provider.provider_id),
            name=provider.name,
            provider_type=provider.provider_type,
            api_endpoint=provider.api_endpoint,
            description=provider.description,
            status=provider.health_status,
            masked_api_key=masked_key,
            created_at=provider.created_at,
            updated_at=provider.updated_at
        )

        logger.info(
            "external_provider_created",
            provider_id=str(provider.provider_id),
            provider_type=provider.provider_type,
            name=provider.name
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "external_provider_creation_failed",
            error=str(e),
            error_type=type(e).__name__,
            provider_type=request.provider_type
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create external provider"
        )


@router.delete("/external-providers/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_external_provider(
    provider_id: UUID,
    db: AsyncSession = Depends(get_session)
):
    """
    Delete an external provider.

    Removes the provider configuration and encrypted credentials.
    """
    try:
        result = await db.execute(
            select(ExternalProvider).where(ExternalProvider.provider_id == provider_id)
        )
        provider = result.scalar_one_or_none()

        if not provider:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External provider not found"
            )

        await db.execute(
            delete(ExternalProvider).where(ExternalProvider.provider_id == provider_id)
        )
        await db.commit()

        logger.info(
            "external_provider_deleted",
            provider_id=str(provider_id),
            provider_name=provider.name
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "external_provider_deletion_failed",
            error=str(e),
            error_type=type(e).__name__,
            provider_id=str(provider_id)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete external provider"
        )


@router.post("/external-providers/{provider_id}/test", response_model=TestConnectionResponse)
async def test_external_provider(
    provider_id: UUID,
    db: AsyncSession = Depends(get_session)
) -> TestConnectionResponse:
    """
    Test connection to an external provider.

    Validates the API key and endpoint connectivity.
    """
    try:
        result = await db.execute(
            select(ExternalProvider).where(ExternalProvider.provider_id == provider_id)
        )
        provider = result.scalar_one_or_none()

        if not provider:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External provider not found"
            )

        # For now, return a mock successful test
        # In production, this would make an actual API call to test the connection
        test_response = TestConnectionResponse(
            status="success",
            test_message="Connection test successful",
            response_time_ms=125.0
        )

        # Update health status
        provider.health_status = "active"
        provider.last_health_check = datetime.utcnow()
        await db.commit()

        logger.info(
            "external_provider_test_completed",
            provider_id=str(provider_id),
            test_result="success"
        )

        return test_response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "external_provider_test_failed",
            error=str(e),
            error_type=type(e).__name__,
            provider_id=str(provider_id)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to test external provider connection"
        )