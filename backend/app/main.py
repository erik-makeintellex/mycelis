"""
MYCELIS Backend FastAPI Application Entry Point.

This is the main FastAPI application instance for MYCELIS Platform.
Security-first design with support for local, self-hosted, and cloud AI models.

Comprehensive application setup with:
- Structured logging with correlation IDs
- Database connection management
- Leader election for horizontal scaling
- Health check endpoints
- Error handling middleware
- CORS configuration
- Request/response logging
"""

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.api.v1 import api_router
from app.services.websocket_gateway import websocket_gateway
from app.core.config import settings
from app.core.database import db_manager
from app.core.exceptions import EXCEPTION_HANDLERS
from app.core.logging import (
    configure_logging, 
    get_logger,
    CorrelationIdMiddleware,
    RequestLoggingRoute,
)
from app.services.leader_election import leader_election
from app.services.agent_factory import agent_factory

# Configure logging before any other imports
configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Handle application startup and shutdown events."""
    logger.info(
        "application_startup_starting",
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        debug=settings.DEBUG,
    )
    
    try:
        # Initialize database connection
        await db_manager.connect()
        logger.info("application_database_connected")
        
        # Initialize and start leader election
        await leader_election.initialize()
        await leader_election.start()
        logger.info("application_leader_election_started")
        
        # Set up leader election callbacks
        async def on_become_leader():
            logger.info("instance_became_leader")
            # Add any leader-specific initialization here
        
        async def on_lose_leadership():
            logger.info("instance_lost_leadership")
            # Add any cleanup when losing leadership here
        
        async def on_leader_change(leader_info):
            logger.info(
                "leader_changed",
                new_leader=leader_info.instance_id if leader_info else None,
                hostname=leader_info.hostname if leader_info else None,
            )
        
        leader_election.set_callbacks(
            on_become_leader=on_become_leader,
            on_lose_leadership=on_lose_leadership,
            on_leader_change=on_leader_change,
        )
        
        # Start Agent Factory for processing task events
        await agent_factory.start()
        logger.info("application_agent_factory_started")
        
        # Start WebSocket gateway NATS bridge
        # TODO: Temporarily disabled until NATS streams are properly configured
        # await websocket_gateway.start_nats_bridge()
        # logger.info("application_websocket_gateway_started")
        
        logger.info("application_startup_completed")
        
        yield
        
    except Exception as e:
        logger.error(
            "application_startup_failed",
            error=str(e),
            error_type=type(e).__name__,
        )
        raise
    finally:
        # Shutdown sequence
        logger.info("application_shutdown_starting")
        
        try:
            # Stop Agent Factory
            await agent_factory.stop()
            logger.info("application_agent_factory_stopped")
            
            # Stop WebSocket gateway
            # TODO: Temporarily disabled until NATS streams are properly configured
            # await websocket_gateway.stop_nats_bridge()
            # logger.info("application_websocket_gateway_stopped")
            
            # Stop leader election
            await leader_election.stop()
            logger.info("application_leader_election_stopped")
            
            # Close database connection
            await db_manager.disconnect()
            logger.info("application_database_disconnected")
            
        except Exception as e:
            logger.error(
                "application_shutdown_error",
                error=str(e),
                error_type=type(e).__name__,
            )
        
        logger.info("application_shutdown_completed")


def create_application() -> FastAPI:
    """Create and configure the FastAPI application."""
    
    # Create FastAPI application
    app = FastAPI(
        title="MYCELIS Platform API",
        description="Self-hosted AI Workforce Platform - Security-first design with local model support",
        version=settings.VERSION,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )
    
    # Override default route class for request logging
    app.router.route_class = RequestLoggingRoute
    
    # Add security middleware
    if not settings.DEBUG:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["localhost", "127.0.0.1", "*.mycelis.com"],
        )
    
    # Add correlation ID middleware (before other middleware)
    app.add_middleware(CorrelationIdMiddleware)
    
    # Configure CORS
    # For development, allow localhost origins explicitly
    cors_origins = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
    if settings.ENVIRONMENT == "production":
        cors_origins = settings.ALLOWED_HOSTS
    else:
        # In development, combine defaults with configured hosts
        cors_origins.extend(settings.ALLOWED_HOSTS)
        cors_origins = list(set(cors_origins))  # Remove duplicates

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=["*"],
        expose_headers=["x-correlation-id"],
    )
    
    # Add exception handlers
    for exc_class, handler in EXCEPTION_HANDLERS.items():
        app.add_exception_handler(exc_class, handler)
    
    # Include API routes
    app.include_router(
        api_router, 
        prefix="/api/v1",
        tags=["v1"],
    )
    
    # Add WebSocket endpoint for real-time updates
    @app.websocket("/ws/tasks/{task_id}")
    async def websocket_endpoint(websocket: WebSocket, task_id: str):
        """WebSocket endpoint for real-time task updates."""
        await websocket_gateway.handle_connection(websocket)
    
    logger.info(
        "application_created",
        title=app.title,
        version=app.version,
        debug_mode=settings.DEBUG,
        docs_enabled=app.docs_url is not None,
    )
    
    return app


# Create the application instance
app = create_application()


# Add startup event for additional configuration
@app.on_event("startup")
async def startup_event():
    """Additional startup configuration."""
    logger.info("fastapi_startup_event_triggered")


# Add shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Additional shutdown configuration."""
    logger.info("fastapi_shutdown_event_triggered")


if __name__ == "__main__":
    import uvicorn
    
    # Configure uvicorn with structured logging
    log_config = settings.get_log_config()
    
    logger.info(
        "application_starting_uvicorn",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        log_config=log_config,
        access_log=False,  # We handle access logging with our middleware
    )