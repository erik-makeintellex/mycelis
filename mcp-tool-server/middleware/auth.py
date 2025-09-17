"""
Authentication Middleware - Internal token verification for MCP Tool Server.

This module provides authentication middleware for verifying internal tokens
from the main MYCELIS backend service. Ensures only authorized requests
can access tool execution and management endpoints.

Security Features:
- Internal token validation for service-to-service communication
- Request context extraction and validation
- Comprehensive audit logging for security events
- Rate limiting integration and IP tracking
"""

from typing import Dict, Any
from fastapi import HTTPException, status, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from config import settings
from .logging import get_logger

logger = get_logger(__name__)
security = HTTPBearer(auto_error=False)


async def verify_internal_token(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    """Verify internal authentication token for service-to-service communication.
    
    Validates the internal token provided in the Authorization header to ensure
    requests are coming from authorized MYCELIS backend services. Includes
    comprehensive logging and security validation.
    
    :param request: FastAPI request object for context extraction
    :type request: Request
    :param credentials: HTTP Bearer token credentials
    :type credentials: HTTPAuthorizationCredentials
    :return: Authentication context with validated information
    :rtype: Dict[str, Any]
    :raises HTTPException: For invalid or missing authentication
    """
    
    # Extract client information for logging
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    
    # Check if credentials are provided
    if not credentials:
        logger.warning(
            "authentication_failed_no_credentials",
            client_ip=client_ip,
            user_agent=user_agent,
            endpoint=str(request.url)
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Validate token
    provided_token = credentials.credentials
    if not provided_token or provided_token != settings.INTERNAL_TOKEN:
        logger.warning(
            "authentication_failed_invalid_token",
            client_ip=client_ip,
            user_agent=user_agent,
            endpoint=str(request.url),
            token_length=len(provided_token) if provided_token else 0
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Log successful authentication
    logger.debug(
        "authentication_successful",
        client_ip=client_ip,
        endpoint=str(request.url)
    )
    
    # Return authentication context
    return {
        "authenticated": True,
        "client_ip": client_ip,
        "user_agent": user_agent,
        "endpoint": str(request.url),
        "method": request.method
    }