"""Authentication helpers (deprecated in favor of `arbitek.utils.jwt`)."""

from datetime import timedelta
from typing import Optional, Dict, Any
import structlog

from ..utils.jwt import (
    InvalidTokenError,
    create_access_token as utils_create_access_token,
    decode_access_token,
    extract_token_from_header as utils_extract_token,
)

logger = structlog.get_logger()


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """Backward-compatible wrapper around `utils.jwt.create_access_token`."""

    token = utils_create_access_token(
        subject=data.get("sub", ""),
        expires_delta=expires_delta,
        additional_claims={k: v for k, v in data.items() if k != "sub"},
    )
    logger.info("auth.token_created", user_id=data.get("sub"))
    return token


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode a token returning payload or None on failure."""

    try:
        payload = decode_access_token(token)
        logger.info("auth.token_verified", user_id=payload.get("sub"))
        return payload
    except InvalidTokenError as exc:
        logger.warning("auth.token_invalid", error=str(exc))
        return None


def extract_token_from_header(authorization: Optional[str]) -> Optional[str]:
    """Wrapper for header token extraction."""

    return utils_extract_token(authorization)


def create_api_key(user_id: str, prefix: str = "ak") -> str:
    """Simple API key helper (legacy)."""

    import secrets

    key = secrets.token_urlsafe(32)
    api_key = f"{prefix}_{user_id}_{key}"
    logger.info("auth.api_key_created", user_id=user_id)
    return api_key


def verify_api_key(api_key: str) -> Optional[str]:
    """Validate API key format (legacy helper)."""

    try:
        parts = api_key.split("_")
        if len(parts) < 3:
            return None
        prefix, user_id = parts[0], parts[1]
        if prefix == "ak" and user_id:
            logger.info("auth.api_key_verified", user_id=user_id)
            return user_id
        return None
    except Exception as exc:
        logger.warning("auth.api_key_invalid", error=str(exc))
        return None
