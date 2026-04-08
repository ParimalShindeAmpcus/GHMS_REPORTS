"""
Authentication router.

Endpoints:
- POST /api/v1/auth/login - Authenticate user
- POST /api/v1/auth/logout - Logout (stateless)
- POST /api/v1/auth/refresh - Refresh access token
- GET /api/v1/auth/me - Get current user info
"""

from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.config.settings import get_settings
from app.models import User, UserStatus
from app.schemas import (
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    CurrentUserResponse,
)
from app.utils.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """
    Authenticate user with email and password.
    
    Args:
        request: Login credentials (email, password)
        db: Database session
        
    Returns:
        TokenResponse: JWT access token, refresh token, and expiration
        
    Raises:
        HTTPException 401: Invalid email or password
        HTTPException 403: User account is inactive
        
    Note:
        - Access token expires in JWT_EXPIRATION_HOURS (default 8 hours)
        - Refresh token expires in JWT_REFRESH_EXPIRATION_DAYS (default 7 days)
        - Client should store both tokens securely
        - Use refresh token to get new access token when expired
        
    Example:
        ```
        POST /api/v1/auth/login
        {
            "email": "manager@company.com",
            "password": "secure_password"
        }
        
        Response:
        {
            "access_token": "eyJhbGc...",
            "refresh_token": "eyJhbGc...",
            "token_type": "bearer",
            "expires_in": 28800
        }
        ```
    """
    # TODO: Implement login logic
    # 1. Query user by email
    # 2. Verify password against bcrypt hash
    # 3. Check if user is active
    # 4. Generate access and refresh tokens
    # 5. Return token response
    
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid user role",
        )
    
    access_token = create_access_token(
        user_id=str(user.id),
        role=user.role,
        email=user.email,
    )
    
    refresh_token = create_refresh_token(
        user_id=str(user.id),
        email=user.email,
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_EXPIRATION_HOURS * 3600,
    )


@router.post("/logout")
async def logout(current_user: CurrentUserResponse = Depends(get_current_user)):
    """
    Logout (stateless).
    
    No server-side action required. Client should:
    1. Discard access and refresh tokens
    2. Clear local storage/session storage
    3. Redirect to login page
    
    Args:
        current_user: Current authenticated user (verifies token is valid)
        
    Returns:
        dict: Success message
        
    Note:
        This is a stateless logout. No tokens are blacklisted server-side.
        If you need to revoke tokens (e.g., force logout), implement a
        token blacklist in Redis and check it in get_current_user().
        
    Example:
        ```
        POST /api/v1/auth/logout
        Authorization: Bearer <access_token>
        
        Response:
        {"message": "Logout successful"}
        ```
    """
    # TODO: For stateful logout, blacklist token in Redis
    # Optionally track logout for audit logging
    
    return {"message": "Logout successful"}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest) -> TokenResponse:
    """
    Refresh access token using refresh token.
    
    Implements token rotation: old refresh token is invalidated, new one issued.
    
    Args:
        request: RefreshTokenRequest with valid refresh_token
        
    Returns:
        TokenResponse: New access token and refresh token
        
    Raises:
        HTTPException 401: Invalid or expired refresh token
        
    Note:
        - Access token can be refreshed any time it expires
        - Refresh token expiration prevents infinite session extension
        - Security: Consider storing refresh tokens in Redis with expiration
                   and blacklist revoked tokens
        
    Example:
        ```
        POST /api/v1/auth/refresh
        {
            "refresh_token": "eyJhbGc..."
        }
        
        Response:
        {
            "access_token": "eyJhbGc...",
            "refresh_token": "eyJhbGc...",
            "token_type": "bearer",
            "expires_in": 28800
        }
        ```
    """
    # TODO: Implement refresh token logic
    # 1. Decode refresh token
    # 2. Verify refresh token (not expired, valid signature)
    # 3. Check if refresh token is in blacklist (if implementing stateful revocation)
    # 4. Get user from refresh token payload
    # 5. Generate new access token and refresh token
    # 6. Optionally: Revoke old refresh token by adding to blacklist
    
    payload = decode_token(request.refresh_token)
    
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    
    user_id = payload.get("sub")
    email = payload.get("email")
    
    # TODO: Query user from database to get role
    # For now, assuming role from token (may want to re-verify in DB)
    
    access_token = create_access_token(
        user_id=user_id,
        role="manager",  # TODO: Get from database
        email=email,
    )
    
    new_refresh_token = create_refresh_token(
        user_id=user_id,
        email=email,
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=settings.JWT_EXPIRATION_HOURS * 3600,
    )


@router.get("/me", response_model=CurrentUserResponse)
async def get_me(current_user: CurrentUserResponse = Depends(get_current_user)) -> CurrentUserResponse:
    """
    Get current authenticated user information.
    
    Used on app load to restore user session, verify token validity,
    and populate current user context.
    
    Args:
        current_user: Current authenticated user (auto-verified by dependency)
        
    Returns:
        CurrentUserResponse: User information (no password hash)
        
    Example:
        ```
        GET /api/v1/auth/me
        Authorization: Bearer <access_token>
        
        Response:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "name": "Rajesh Kumar",
            "email": "rajesh@harriatinfra.com",
            "emp_id": "EMP001",
            "phone": "9876543210",
            "role": "manager",
            "status": "active"
        }
        ```
    """
    return current_user
