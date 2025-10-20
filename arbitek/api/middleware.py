"""API middleware components"""

import time
import structlog
from datetime import datetime, timezone
from fastapi import Request
from starlette.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from ..security.auth import verify_token, extract_token_from_header

logger = structlog.get_logger()


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        logger.info(
            "request.start",
            method=request.method,
            path=request.url.path,
            client=request.client.host if request.client else None
        )

        response = await call_next(request)

        duration = time.time() - start_time

        logger.info(
            "request.complete",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration * 1000
        )

        response.headers["X-Process-Time"] = str(duration)
        return response


class ValidationMiddleware(BaseHTTPMiddleware):
    """Middleware for request validation"""

    async def dispatch(self, request: Request, call_next):
        # Limit max request size (10MB)
        if request.headers.get("content-length"):
            content_length = int(request.headers["content-length"])
            max_size = 10 * 1024 * 1024  # 10MB

            if content_length > max_size:
                return JSONResponse(
                    status_code=413,
                    content={
                        "error": "Request too large",
                        "max_size_mb": max_size / (1024 * 1024),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )

        return await call_next(request)


PUBLIC_PATH_PREFIXES = [
    "/metrics",
    "/api/v1/metrics",
    "/api/v1/health",
    "/api/v1/ingest",
    "/api/v1/auth/login",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/.well-known",
]


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware for authentication and authorization"""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Allow public paths without auth (exact match or prefix)
        for prefix in PUBLIC_PATH_PREFIXES:
            if path == prefix or path.startswith(prefix + "/"):
                return await call_next(request)

        # Allow non-API paths
        if not path.startswith("/api/v1"):
            return await call_next(request)

        authorization = request.headers.get("Authorization")
        token = extract_token_from_header(authorization)

        if not token:
            logger.debug("auth.missing_token", path=path, method=request.method)
            return JSONResponse(
                status_code=401,
                content={
                    "error": "Invalid or expired token",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            )

        payload = verify_token(token)

        if payload is None:
            logger.debug("auth.invalid_token", path=path, method=request.method)
            return JSONResponse(
                status_code=401,
                content={
                    "error": "Invalid or expired token",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            )

        request.state.user = payload

        response = await call_next(request)
        return response
