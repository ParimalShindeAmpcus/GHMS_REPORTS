"""
FastAPI application factory and configuration.

This module sets up the FastAPI application with:
- Routers for all API endpoints
- Middleware for CORS, logging, rate limiting
- Error handlers
- Startup/shutdown events
- OpenAPI documentation
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config.settings import get_settings
from app.database import init_db, close_db
from app.routers import (
    auth_router,
    users_router,
    guest_houses_router,
    rooms_router,
    bookings_router,
    maintenance_router,
    settings_reports_router,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan management.
    
    Handles startup and shutdown events:
    - Startup: Initialize database (optional, non-blocking)
    - Shutdown: Close database connections
    """
    # Startup
    print(f"✅ {settings.APP_NAME} started in {settings.ENVIRONMENT} mode")
    
    # Try to initialize database, but don't block if unavailable
    try:
        if settings.ENVIRONMENT != "development" or not settings.SKIP_DB_INIT:
            await init_db()
            print("✅ Database initialized")
        else:
            print("⚠️  Database initialization skipped (SKIP_DB_INIT=True)")
    except Exception as e:
        print(f"⚠️  Database connection failed: {str(e)}")
        print("   App will run without database. API endpoints will fail on DB queries.")
        print("   To fix: Setup PostgreSQL and update .env with correct DATABASE_URL")
    
    yield
    
    # Shutdown
    try:
        await close_db()
        print("✅ Database connections closed")
    except Exception as e:
        print(f"⚠️  Error closing database: {str(e)}")


def create_app() -> FastAPI:
    """
    FastAPI application factory.
    
    Creates and configures the FastAPI application with:
    - All API routers
    - CORS middleware
    - Error handlers
    - Startup/shutdown events
    
    Returns:
        FastAPI: Configured FastAPI application
        
    Usage:
        ```python
        from app.main import create_app
        
        app = create_app()
        
        if __name__ == "__main__":
            import uvicorn
            uvicorn.run(app, host="0.0.0.0", port=8000)
        ```
    """
    app = FastAPI(
        title=settings.APP_NAME,
        description="Guest House Management System API",
        version="1.0.0",
        docs_url="/docs",  # Swagger UI
        redoc_url="/redoc",  # ReDoc
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        lifespan=lifespan,
    )
    
    # ========================================================================
    # MIDDLEWARE
    # ========================================================================
    
    # CORS Middleware - Allow cross-origin requests from frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Total-Count", "X-Pages"],  # Custom headers for pagination
    )
    
    # TODO: Add rate limiting middleware
    # from slowapi import Limiter
    # from slowapi.util import get_remote_address
    # limiter = Limiter(key_func=get_remote_address)
    # app.state.limiter = limiter
    
    # TODO: Add request/response logging middleware
    # TODO: Add error tracking middleware (Sentry, etc.)
    
    # ========================================================================
    # ROUTERS
    # ========================================================================
    
    # Include all routers with API version prefix
    app.include_router(auth_router, prefix=settings.API_V1_STR)
    app.include_router(users_router, prefix=settings.API_V1_STR)
    app.include_router(guest_houses_router, prefix=settings.API_V1_STR)
    app.include_router(rooms_router, prefix=settings.API_V1_STR)
    app.include_router(bookings_router, prefix=settings.API_V1_STR)
    app.include_router(maintenance_router, prefix=settings.API_V1_STR)
    app.include_router(settings_reports_router, prefix=settings.API_V1_STR)
    
    # ========================================================================
    # ROOT ENDPOINT
    # ========================================================================
    
    @app.get("/")
    async def root():
        """Root endpoint - health check and API info."""
        return {
            "name": settings.APP_NAME,
            "version": "1.0.0",
            "status": "running",
            "environment": settings.ENVIRONMENT,
            "docs": {
                "swagger": "/docs",
                "redoc": "/redoc",
                "openapi_schema": f"{settings.API_V1_STR}/openapi.json",
            },
        }
    
    @app.get("/health")
    async def health():
        """Health check endpoint."""
        return {"status": "healthy"}
    
    # ========================================================================
    # ERROR HANDLERS
    # ========================================================================
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request, exc):
        """
        Global exception handler for unhandled exceptions.
        
        Returns standardized error response.
        """
        import traceback
        
        if settings.DEBUG:
            traceback.print_exc()
        
        return {
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": str(exc) if settings.DEBUG else "Internal server error",
            },
        }
    
    return app


# Create application instance
app = create_app()
