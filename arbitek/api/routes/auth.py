"""Authentication routes for Arbitek Bot API."""

from datetime import timedelta, datetime

from fastapi import APIRouter, HTTPException, status
import structlog

from ...config import settings
from ..models import LoginRequest, LoginResponse
from ...utils.jwt import create_access_token, get_default_expiry_seconds

logger = structlog.get_logger()

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse, summary="Authenticate and receive JWT")
async def login(payload: LoginRequest) -> LoginResponse:
    """Authenticate administrator credentials and issue a JWT access token."""

    if not (
        payload.username == settings.admin_username
        and payload.password == settings.admin_password
    ):
        logger.warning("auth.login.failed", username=payload.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    expires_delta = timedelta(minutes=settings.jwt_expiration_minutes)
    token = create_access_token(subject=payload.username, expires_delta=expires_delta)

    logger.info("auth.login.success", username=payload.username)
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in=get_default_expiry_seconds(),
    )
