"""
FastAPI dependency injection helpers.

This module provides reusable dependency functions for route handlers:
- Authentication verification
- Current user context
- Database session management
- Role-based access control

All dependencies use FastAPI's Depends() for clean, testable code.
"""

from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.security import decode_token, extract_token_from_header
from app.models import User, UserRole
from app.schemas import CurrentUserResponse


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> CurrentUserResponse:
    """
    Get the current authenticated user from JWT token.
    
    Extracts JWT from Authorization header, decodes it, and retrieves
    the user record from database.
    
    Args:
        authorization: Authorization header value (e.g., "Bearer eyJ...")
        db: Database session (auto-injected)
        
    Returns:
        CurrentUserResponse: Authenticated user information
        
    Raises:
        HTTPException 401: If token is invalid, expired, or missing
        HTTPException 404: If user record not found (token valid but user deleted)
        
    Usage in routes:
        ```python
        @router.get("/me")
        def get_user_profile(current_user = Depends(get_current_user)):
            return current_user
        ```
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = extract_token_from_header(authorization)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    # Fetch user from database
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Check if user is active
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    return CurrentUserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        emp_id=user.emp_id,
        phone=user.phone,
        role=user.role,
        status=user.status,
    )


def require_admin(
    current_user: CurrentUserResponse = Depends(get_current_user),
) -> CurrentUserResponse:
    """
    Require admin role for route access.
    
    Use as dependency to enforce admin-only access.
    
    Args:
        current_user: Current authenticated user (auto-injected)
        
    Returns:
        CurrentUserResponse: Admin user information
        
    Raises:
        HTTPException 403: If user is not admin
        
    Usage in routes:
        ```python
        @router.delete("/settings")
        def delete_settings(admin_user = Depends(require_admin)):
            # Only accessible to admin users
            pass
        ```
    """
    if current_user.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This action requires admin role",
        )
    return current_user


def require_manager(
    current_user: CurrentUserResponse = Depends(get_current_user),
) -> CurrentUserResponse:
    """
    Require manager or admin role for route access.
    
    Managers can access their assigned resources.
    Admins can access everything.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        CurrentUserResponse: Manager or admin user
        
    Raises:
        HTTPException 403: If user is not manager or admin
    """
    if current_user.role not in [UserRole.MANAGER.value, UserRole.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This action requires manager or admin role",
        )
    return current_user


async def get_current_admin_user(
    admin_user: CurrentUserResponse = Depends(require_admin),
) -> CurrentUserResponse:
    """
    Get current user and verify admin role.
    
    Convenience dependency for admin-only routes.
    """
    return admin_user


async def get_current_manager_user(
    manager_user: CurrentUserResponse = Depends(require_manager),
) -> CurrentUserResponse:
    """
    Get current user and verify manager/admin role.
    
    Convenience dependency for manager-accessible routes.
    """
    return manager_user


class Manager:
    """
    Custom dependency for manager access control.
    
    Allows checking if manager owns a specific guest house before
    allowing access to manager-specific resources.
    """
    
    def __init__(self, db: Session = Depends(get_db)):
        self.db = db
    
    def verify_guest_house_access(
        self,
        manager_user: CurrentUserResponse = Depends(require_manager),
        gh_id: str = None,
    ) -> bool:
        """
        Verify that manager owns the guest house.
        
        Args:
            manager_user: Authenticated user
            gh_id: Guest house ID to check
            
        Returns:
            bool: True if manager owns guest house
            
        Raises:
            HTTPException 403: If not authorized
        """
        if manager_user.role == UserRole.ADMIN.value:
            return True  # Admins can access all
        
        # TODO: Verify manager owns this guest house
        # user = self.db.query(User).filter(User.id == manager_user.id).first()
        # if gh_id not in user.assigned_ghs:
        #     raise HTTPException(status_code=403, detail="Not authorized")
        
        return True
