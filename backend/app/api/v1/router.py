"""
Main API Router for Version 1.

Combines all v1 endpoints with proper error handling, middleware,
and dependency injection.
"""

from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.teams import router as teams_router
from app.api.v1.tasks import router as tasks_router
from app.api.v1.agent_personas import router as agent_personas_router
from app.api.v1.persona_analytics import router as persona_analytics_router
from app.api.v1.tool_definitions import router as tool_definitions_router
from app.api.v1.external_providers import router as external_providers_router
from app.api.v1.backend_connections import router as backend_connections_router

# Create main API router for v1
api_router = APIRouter()

# Include health check routes (no prefix, as they're top-level)
api_router.include_router(
    health_router,
    tags=["health"],
)

# Include AI Teams management routes
api_router.include_router(
    teams_router,
    prefix="/teams",
    tags=["teams"],
)

# Include Task management routes  
api_router.include_router(
    tasks_router,
    prefix="/tasks",
    tags=["tasks"],
)

# Include Agent Personas management routes
api_router.include_router(
    agent_personas_router,
    tags=["agent-personas"],
)

# Include Agent Personas analytics routes
api_router.include_router(
    persona_analytics_router,
    tags=["agent-personas"],
)

# Include Tool Definitions management routes
api_router.include_router(
    tool_definitions_router,
    tags=["tools"],
)

# Include External Providers management routes
api_router.include_router(
    external_providers_router,
    tags=["external-providers"],
)

# Include Backend Connections management routes
api_router.include_router(
    backend_connections_router,
    prefix="/backend-connections",
    tags=["backend-connections"],
)