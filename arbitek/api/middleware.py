"""API middleware components"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import time
import structlog
from datetime import datetime

from ..config import settings

logger = structlog.get_logger()


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(
            "request.start",
            method=request.method,
            path=request.url.path,
            client=request.client.host if request.client else None
        )
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Log response
        logger.info(
            "request.complete",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration * 1000
        )
        
        # Add custom headers
        response.headers["X-Process-Time"] = str(duration)
        
        return response


class ValidationMiddleware(BaseHTTPMiddleware):
    """Middleware for request validation"""
    
    async def dispatch(self, request: Request, call_next):
        # Add custom validation logic here
        # For example: rate limiting, request size limits, etc.
        
        # Check content length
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
        
        response = await call_next(request)
        return response


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware for authentication and authorization"""
    
    EXEMPT_PATHS = ["/docs", "/redoc", "/openapi.json", "/api/v1/health", "/metrics"]
    
    async def dispatch(self, request: Request, call_next):
        # Skip auth for exempt paths
        if any(request.url.path.startswith(path) for path in self.EXEMPT_PATHS):
            return await call_next(request)
        
        # Check for API key or JWT token
        auth_header = request.headers.get("authorization")
        api_key = request.headers.get("x-api-key")
        
        # For now, we'll allow requests without auth in development
        # In production, implement proper JWT validation
        if not settings.debug:
            if not auth_header and not api_key:
                return JSONResponse(
                    status_code=401,
                    content={
                        "error": "Authentication required",
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )
        
        response = await call_next(request)
        return response
