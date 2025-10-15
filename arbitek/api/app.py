"""FastAPI application setup"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
from datetime import datetime
import structlog

from ..config import settings
from .routes import ingest, tasks, risk, compliance, metrics, health
from .middleware import AuthMiddleware, LoggingMiddleware, ValidationMiddleware

logger = structlog.get_logger()


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Arbitek Bot API",
        description="LangGraph Multi-Agent Workflow System",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Custom middleware
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(ValidationMiddleware)
    app.add_middleware(AuthMiddleware)
    
    # Include routers
    app.include_router(ingest.router, prefix="/api/v1", tags=["ingest"])
    app.include_router(tasks.router, prefix="/api/v1", tags=["tasks"])
    app.include_router(risk.router, prefix="/api/v1", tags=["risk"])
    app.include_router(compliance.router, prefix="/api/v1", tags=["compliance"])
    app.include_router(metrics.router, prefix="/api/v1", tags=["metrics"])
    app.include_router(health.router, prefix="/api/v1", tags=["health"])
    
    # Mount Prometheus metrics endpoint
    if settings.enable_metrics:
        metrics_app = make_asgi_app()
        app.mount("/metrics", metrics_app)
    
    # Exception handlers
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request, exc):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.detail,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request, exc):
        logger.error("unhandled_exception", error=str(exc), path=request.url.path)
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "detail": str(exc) if settings.debug else None,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    # Startup event
    @app.on_event("startup")
    async def startup_event():
        logger.info("api.startup", version="0.1.0", port=settings.api_port)
    
    # Shutdown event
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("api.shutdown")
    
    return app


# Create app instance
app = create_app()
