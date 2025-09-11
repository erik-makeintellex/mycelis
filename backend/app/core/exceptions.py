"""
Custom Exception Classes and Error Handlers for MYCELIS Platform.

Provides structured error handling with proper HTTP status codes,
logging, and consistent error response format.
"""

import traceback
from typing import Any, Dict, Optional, Union

from fastapi import HTTPException, Request, status
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.logging import get_logger, correlation_id_var

logger = get_logger(__name__)


class ErrorDetail(BaseModel):
    """Structured error detail model."""
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    correlation_id: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response model."""
    error: ErrorDetail
    timestamp: float
    path: str
    method: str


# Custom Exception Classes

class MYCELISException(Exception):
    """Base exception for MYCELIS-specific errors."""
    
    def __init__(
        self,
        message: str,
        code: str = "MYCELIS_ERROR",
        details: Optional[Dict[str, Any]] = None,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        self.status_code = status_code
        super().__init__(message)


class DatabaseException(MYCELISException):
    """Database-related errors."""
    
    def __init__(
        self,
        message: str = "Database operation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_ERROR",
            details=details,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


class RedisException(MYCELISException):
    """Redis-related errors."""
    
    def __init__(
        self,
        message: str = "Redis operation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="REDIS_ERROR",
            details=details,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


class AIModelException(MYCELISException):
    """AI model-related errors."""
    
    def __init__(
        self,
        message: str = "AI model operation failed",
        details: Optional[Dict[str, Any]] = None,
        status_code: int = status.HTTP_502_BAD_GATEWAY,
    ):
        super().__init__(
            message=message,
            code="AI_MODEL_ERROR",
            details=details,
            status_code=status_code,
        )


class AuthenticationException(MYCELISException):
    """Authentication-related errors."""
    
    def __init__(
        self,
        message: str = "Authentication failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            details=details,
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class AuthorizationException(MYCELISException):
    """Authorization-related errors."""
    
    def __init__(
        self,
        message: str = "Access denied",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            details=details,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class ValidationException(MYCELISException):
    """Data validation errors."""
    
    def __init__(
        self,
        message: str = "Data validation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details=details,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


class ResourceNotFoundException(MYCELISException):
    """Resource not found errors."""
    
    def __init__(
        self,
        message: str = "Resource not found",
        resource_type: Optional[str] = None,
        resource_id: Optional[Union[str, int]] = None,
    ):
        details = {}
        if resource_type:
            details["resource_type"] = resource_type
        if resource_id:
            details["resource_id"] = str(resource_id)
        
        super().__init__(
            message=message,
            code="RESOURCE_NOT_FOUND",
            details=details,
            status_code=status.HTTP_404_NOT_FOUND,
        )


class RateLimitException(MYCELISException):
    """Rate limiting errors."""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
    ):
        details = {}
        if retry_after:
            details["retry_after_seconds"] = retry_after
        
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            details=details,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        )


class ConfigurationException(MYCELISException):
    """Configuration-related errors."""
    
    def __init__(
        self,
        message: str = "Configuration error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="CONFIGURATION_ERROR",
            details=details,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


class AirGappedModeException(MYCELISException):
    """Air-gapped mode restriction errors."""
    
    def __init__(
        self,
        message: str = "Operation not allowed in air-gapped mode",
        operation: Optional[str] = None,
    ):
        details = {}
        if operation:
            details["blocked_operation"] = operation
        
        super().__init__(
            message=message,
            code="AIR_GAPPED_RESTRICTION",
            details=details,
            status_code=status.HTTP_403_FORBIDDEN,
        )


# Error Handler Functions

def create_error_response(
    request: Request,
    code: str,
    message: str,
    details: Optional[Dict[str, Any]] = None,
    status_code: int = 500,
) -> JSONResponse:
    """Create standardized error response."""
    import time
    
    correlation_id = correlation_id_var.get("")
    
    error_detail = ErrorDetail(
        code=code,
        message=message,
        details=details,
        correlation_id=correlation_id,
    )
    
    error_response = ErrorResponse(
        error=error_detail,
        timestamp=time.time(),
        path=str(request.url.path),
        method=request.method,
    )
    
    return JSONResponse(
        status_code=status_code,
        content=error_response.dict(),
        headers={"x-correlation-id": correlation_id} if correlation_id else {},
    )


async def mycelis_exception_handler(request: Request, exc: MYCELISException) -> JSONResponse:
    """Handle custom MYCELIS exceptions."""
    logger.error(
        "mycelis_exception_occurred",
        error_code=exc.code,
        error_message=exc.message,
        details=exc.details,
        path=str(request.url.path),
        method=request.method,
        status_code=exc.status_code,
    )
    
    return create_error_response(
        request=request,
        code=exc.code,
        message=exc.message,
        details=exc.details,
        status_code=exc.status_code,
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle FastAPI HTTP exceptions."""
    logger.warning(
        "http_exception_occurred",
        status_code=exc.status_code,
        detail=exc.detail,
        path=str(request.url.path),
        method=request.method,
    )
    
    return create_error_response(
        request=request,
        code="HTTP_ERROR",
        message=str(exc.detail),
        status_code=exc.status_code,
    )


async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Handle Starlette HTTP exceptions."""
    logger.warning(
        "starlette_exception_occurred",
        status_code=exc.status_code,
        detail=exc.detail,
        path=str(request.url.path),
        method=request.method,
    )
    
    return create_error_response(
        request=request,
        code="HTTP_ERROR",
        message=str(exc.detail),
        status_code=exc.status_code,
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle Pydantic validation exceptions."""
    error_details = []
    for error in exc.errors():
        error_details.append({
            "field": ".".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
            "input": error.get("input"),
        })
    
    logger.warning(
        "validation_exception_occurred",
        errors=error_details,
        path=str(request.url.path),
        method=request.method,
    )
    
    return create_error_response(
        request=request,
        code="VALIDATION_ERROR",
        message="Request validation failed",
        details={"validation_errors": error_details},
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )


async def response_validation_exception_handler(request: Request, exc: ResponseValidationError) -> JSONResponse:
    """Handle response validation exceptions."""
    logger.error(
        "response_validation_exception_occurred",
        errors=exc.errors(),
        path=str(request.url.path),
        method=request.method,
    )
    
    # Don't expose internal validation errors to users in production
    if settings.is_production():
        message = "Internal server error"
        details = None
    else:
        message = "Response validation failed"
        details = {"validation_errors": exc.errors()}
    
    return create_error_response(
        request=request,
        code="RESPONSE_VALIDATION_ERROR",
        message=message,
        details=details,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    correlation_id = correlation_id_var.get("")
    
    # Log full traceback for debugging
    logger.error(
        "unexpected_exception_occurred",
        error_type=type(exc).__name__,
        error_message=str(exc),
        traceback=traceback.format_exc(),
        path=str(request.url.path),
        method=request.method,
        correlation_id=correlation_id,
    )
    
    # Don't expose internal error details in production
    if settings.is_production():
        message = "Internal server error"
        details = None
    else:
        message = f"{type(exc).__name__}: {str(exc)}"
        details = {"traceback": traceback.format_exc().split("\n")}
    
    return create_error_response(
        request=request,
        code="INTERNAL_SERVER_ERROR",
        message=message,
        details=details,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


# Exception handler mapping
EXCEPTION_HANDLERS = {
    MYCELISException: mycelis_exception_handler,
    HTTPException: http_exception_handler,
    StarletteHTTPException: starlette_http_exception_handler,
    RequestValidationError: validation_exception_handler,
    ResponseValidationError: response_validation_exception_handler,
    Exception: generic_exception_handler,
}