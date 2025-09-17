"""
Task Management API Endpoints for MYCELIS Platform.

Combined FastAPI router containing all task management endpoints.
This module aggregates the modular endpoint implementations for
a unified API interface while maintaining the 250-line limit.
"""

from fastapi import APIRouter

from .task_endpoints import router as task_router
from .context_endpoints import router as context_router

# Create main router
router = APIRouter()

# Include all endpoint groups
router.include_router(task_router, tags=["tasks"])
router.include_router(context_router, tags=["tasks"])