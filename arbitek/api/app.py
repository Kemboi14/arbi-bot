"""FastAPI application setup"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
from prometheus_client import make_asgi_app
from datetime import datetime
import structlog

from ..config import settings
from .routes import auth, ingest, tasks, risk, compliance, metrics, health
from .middleware import AuthMiddleware, LoggingMiddleware, ValidationMiddleware

logger = structlog.get_logger()


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""

    app = FastAPI(
        title="Arbitek Bot API",
        description="""
        # Arbitek Bot - Multi-Agent Workflow System API

        A comprehensive AI-powered workflow orchestration system built with LangGraph and FastAPI.

        ## Features

        * **Task Ingestion**: Submit and process various types of tasks
        * **Real-time Monitoring**: Track task progress and system metrics
        * **Risk Assessment**: Evaluate tasks for potential risks
        * **Compliance Checking**: Ensure regulatory compliance
        * **Multi-Agent Orchestration**: Coordinate multiple AI agents
        * **Compliance Checking**: Ensure regulatory compliance across operations
        * **Metrics & Analytics**: Comprehensive performance monitoring

        ## Authentication

        Some endpoints require authentication. Obtain a JWT via `POST /api/v1/auth/login`
        (default credentials: `admin` / `password`) and include it in the `Authorization` header:
        ```
        Authorization: Bearer <your-jwt-token>
        ```

        ## Rate Limiting

        API requests are rate-limited. Check response headers for rate limit information.

        ## Error Handling

        All errors return appropriate HTTP status codes with detailed error messages in JSON format.
        """,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        contact={
            "name": "Arbitek Bot Support",
            "email": "support@arbitek.bot",
        },
        license_info={
            "name": "MIT",
        },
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
    app.include_router(auth.router)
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

    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema

        openapi_schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )

        security_scheme_name = "JWTAuth"
        components = openapi_schema.setdefault("components", {})
        security_schemes = components.setdefault("securitySchemes", {})
        security_schemes[security_scheme_name] = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Authenticate via /api/v1/auth/login and paste the token here.",
        }

        protected_prefixes = (
            "/api/v1/tasks",
            "/api/v1/risk",
            "/api/v1/compliance",
        )

        for path, path_item in openapi_schema.get("paths", {}).items():
            if any(path.startswith(prefix) for prefix in protected_prefixes):
                for method, operation in path_item.items():
                    if isinstance(operation, dict):
                        operation.setdefault("security", [])
                        requirement = {security_scheme_name: []}
                        if requirement not in operation["security"]:
                            operation["security"].append(requirement)

        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi
    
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
