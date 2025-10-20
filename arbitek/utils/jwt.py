"""JWT utility functions for Arbitek Bot API."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from jose import JWTError, jwt

from ..config import settings

TOKEN_ALGORITHM = settings.jwt_algorithm
TOKEN_EXPIRE_MINUTES = settings.jwt_expiration_minutes


class InvalidTokenError(Exception):
    """Raised when a JWT token cannot be decoded or fails validation."""


def _current_time() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(
    subject: str,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[Dict[str, Any]] = None,
) -> str:
    """Create a signed JWT access token."""
    expires = _current_time() + (
        expires_delta or timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    )

    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": _current_time(),
        "exp": expires,
    }

    if additional_claims:
        payload.update(additional_claims)

    return jwt.encode(payload, settings.jwt_secret_key, algorithm=TOKEN_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT token, returning its payload."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[TOKEN_ALGORITHM],
        )
        return payload
    except JWTError as exc:
        raise InvalidTokenError("Invalid or expired token") from exc


def extract_token_from_header(authorization: Optional[str]) -> Optional[str]:
    """Extract the bearer token from an Authorization header."""
    if not authorization:
        return None

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return token


def get_default_expiry_seconds() -> int:
    """Utility returning default token expiry in seconds."""
    return TOKEN_EXPIRE_MINUTES * 60
