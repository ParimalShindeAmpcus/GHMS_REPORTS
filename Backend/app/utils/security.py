"""
Security utilities for password hashing and JWT token management.

This module provides:
- Password hashing with bcrypt using passlib
- JWT token generation and validation
- Token refresh token rotation

WARNING: Keep JWT_SECRET_KEY in environment variables. Never commit to version control.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.config.settings import get_settings

settings = get_settings()

# Password hashing configuration
# bcrypt is recommended for password hashing due to built-in salt and cost factor
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,  # Cost factor - higher = more secure but slower
)


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using bcrypt.
    
    Args:
        password (str): Plaintext password to hash
        
    Returns:
        str: Bcrypt hashed password (safe to store in database)
        
    Note:
        The returned hash includes the salt and can be safely stored.
        Use verify_password() to check plaintext passwords against hashes.
        
    Example:
        ```python
        hashed = hash_password("my_secure_password")
        # Store hashed in database
        ```
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash.
    
    Args:
        plain_password (str): Plaintext password to verify
        hashed_password (str): Bcrypt hash from database
        
    Returns:
        bool: True if password matches hash, False otherwise
        
    Example:
        ```python
        if verify_password(user_input, db_user.password_hash):
            # Password is correct
        ```
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


class TokenData(BaseModel):
    """
    Structure of decoded JWT token payload.
    
    The JWT token contains these claims plus standard claims (iat, exp).
    """
    sub: str  # Subject - typically user ID (UUID as string)
    role: str  # User role: "admin" or "manager"
    email: str  # User email
    iat: datetime  # Issued at timestamp
    exp: datetime  # Expiration timestamp


def create_access_token(
    user_id: str,
    role: str,
    email: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    
    Args:
        user_id (str): User ID (typically UUID)
        role (str): User role ("admin" or "manager")
        email (str): User email address
        expires_delta (Optional[timedelta]): Custom expiration time.
                                           Defaults to JWT_EXPIRATION_HOURS from settings
                                           
    Returns:
        str: Encoded JWT token
        
    Note:
        Access tokens are short-lived (default 8 hours).
        Use refresh tokens for long-term session persistence.
        
    Example:
        ```python
        token = create_access_token(
            user_id="550e8400-e29b-41d4-a716-446655440000",
            role="manager",
            email="manager@company.com"
        )
        ```
    """
    if expires_delta is None:
        expires_delta = timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    
    now = datetime.utcnow()
    expire = now + expires_delta
    
    to_encode = {
        "sub": user_id,
        "role": role,
        "email": email,
        "iat": now,
        "exp": expire,
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(user_id: str, email: str) -> str:
    """
    Create a JWT refresh token (longer expiration).
    
    Args:
        user_id (str): User ID
        email (str): User email
        
    Returns:
        str: Encoded refresh token
        
    Note:
        Refresh tokens have longer expiration (default 7 days).
        Should be stored securely in database and only sent via HTTP-only cookies
        in production.
        
    Security Considerations:
        - Store refresh tokens in database with expiration
        - Implement refresh token rotation: invalidate old token on refresh
        - Use HTTP-only cookies in production (no JavaScript access)
    """
    expires_delta = timedelta(days=settings.JWT_REFRESH_EXPIRATION_DAYS)
    
    now = datetime.utcnow()
    expire = now + expires_delta
    
    to_encode = {
        "sub": user_id,
        "email": email,
        "type": "refresh",
        "iat": now,
        "exp": expire,
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and validate a JWT token.
    
    Args:
        token (str): JWT token string
        
    Returns:
        Optional[Dict]: Decoded token payload if valid, None if invalid/expired
        
    Raises:
        JWTError: If token is malformed (caught and returns None)
        
    Example:
        ```python
        payload = decode_token(token)
        if payload:
            user_id = payload.get("sub")
            role = payload.get("role")
        ```
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def extract_token_from_header(authorization: str) -> Optional[str]:
    """
    Extract JWT token from Authorization header.
    
    Expected format: "Bearer <token>"
    
    Args:
        authorization (str): Authorization header value
        
    Returns:
        Optional[str]: Token string if valid format, None otherwise
        
    Example:
        ```python
        token = extract_token_from_header("Bearer eyJhbGc...")
        ```
    """
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None
        return token
    except (ValueError, AttributeError):
        return None
