"""Authentication and JWT token management"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
from jwt.exceptions import InvalidTokenError
import structlog

from ..config import settings

logger = structlog.get_logger()


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token
    
    Args:
        data: Payload data to encode in the token
        expires_delta: Optional expiration time delta
    
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expiration_minutes)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )
    
    logger.info("auth.token_created", user_id=data.get("sub"))
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify and decode a JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        
        logger.info("auth.token_verified", user_id=payload.get("sub"))
        return payload
        
    except InvalidTokenError as e:
        logger.warning("auth.token_invalid", error=str(e))
        return None


def extract_token_from_header(authorization: str) -> Optional[str]:
    """
    Extract token from Authorization header
    
    Args:
        authorization: Authorization header value (e.g., "Bearer <token>")
    
    Returns:
        Token string or None
    """
    if not authorization:
        return None
    
    parts = authorization.split()
    
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    
    return parts[1]


def create_api_key(user_id: str, prefix: str = "ak") -> str:
    """
    Create an API key for a user
    
    Args:
        user_id: User identifier
        prefix: API key prefix
    
    Returns:
        API key string
    """
    import secrets
    
    # Generate a secure random key
    key = secrets.token_urlsafe(32)
    
    # Format: prefix_userid_key
    api_key = f"{prefix}_{user_id}_{key}"
    
    logger.info("auth.api_key_created", user_id=user_id)
    return api_key


def verify_api_key(api_key: str) -> Optional[str]:
    """
    Verify an API key and extract user ID
    
    Args:
        api_key: API key string
    
    Returns:
        User ID if valid, None otherwise
    """
    try:
        parts = api_key.split("_")
        
        if len(parts) < 3:
            return None
        
        prefix = parts[0]
        user_id = parts[1]
        
        # In production, verify against database
        # For now, just validate format
        if prefix == "ak" and user_id:
            logger.info("auth.api_key_verified", user_id=user_id)
            return user_id
        
        return None
        
    except Exception as e:
        logger.warning("auth.api_key_invalid", error=str(e))
        return None
