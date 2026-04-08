"""
Users (Managers) router.

Endpoints for managing user accounts (admin-only).

Endpoints:
- GET /api/v1/users/ - List managers
- POST /api/v1/users/ - Create manager
- GET /api/v1/users/{user_id} - Get manager details
- PUT /api/v1/users/{user_id} - Update manager
- DELETE /api/v1/users/{user_id} - Delete manager
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    User,
    UserRole,
    UserStatus,
    GuestHouse,
    GuestHouseManager,
)
from app.schemas import (
    UserCreateRequest,
    UserUpdateRequest,
    UserResponse,
    UserListResponse,
)
from app.utils.security import hash_password
from app.dependencies import get_current_admin_user

router = APIRouter(prefix="/users", tags=["Users/Managers"])


@router.get("/", response_model=UserListResponse)
async def list_users(
    status_filter: Optional[str] = Query(None, alias="status"),
    role_filter: Optional[str] = Query(None, alias="role"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> UserListResponse:
    """
    List all users (managers) with optional filters.
    
    Admin-only endpoint.
    
    Query Parameters:
        status: Filter by status (ACTIVE, INACTIVE)
        role: Filter by role (ADMIN, MANAGER)
        page: Page number for pagination
        limit: Results per page (max 100)
        
    Returns:
        UserListResponse: Paginated list of users
        
    Example:
        ```
        GET /api/v1/users/?status=ACTIVE&page=1&limit=20
        Authorization: Bearer <admin_token>
        ```
    """
    # TODO: Implement list users
    # 1. Build query with filters
    # 2. Apply pagination (offset, limit)
    # 3. Count total records
    # 4. Return paginated response
    
    query = db.query(User)
    
    if status_filter:
        query = query.filter(User.status == status_filter)
    
    if role_filter:
        query = query.filter(User.role == role_filter)
    
    total = query.count()
    offset = (page - 1) * limit
    users = query.offset(offset).limit(limit).all()
    
    return UserListResponse(
        total=total,
        page=page,
        limit=limit,
        data=[UserResponse.model_validate(u) for u in users],
    )


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: UserCreateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> UserResponse:
    """
    Create new manager user account.
    
    Admin-only endpoint.
    
    Args:
        request: User creation data
        db: Database session
        current_user: Admin user
        
    Returns:
        UserResponse: Created user (without password)
        
    Raises:
        HTTPException 409: Email or emp_id already exists
        
    Security:
        - Password is bcrypt hashed before storage
        - Never store plaintext passwords
        - Generated password should be temporary; user must change on first login
        
    Example:
        ```
        POST /api/v1/users/
        Authorization: Bearer <admin_token>
        {
            "name": "Rajesh Kumar",
            "emp_id": "EMP001",
            "email": "rajesh@bharatinfra.com",
            "phone": "9876543210",
            "password": "temporary_password",
            "role": "manager"
        }
        ```
    """
    # TODO: Implement create user
    # 1. Check email uniqueness
    # 2. Check emp_id uniqueness
    # 3. Hash password with bcrypt
    # 4. Create user record
    # 5. Return created user (no password)
    
    existing_email = db.query(User).filter(User.email == request.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    
    existing_emp_id = db.query(User).filter(User.emp_id == request.emp_id).first()
    if existing_emp_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee ID already exists",
        )
    
    user = User(
        name=request.name,
        emp_id=request.emp_id,
        email=request.email,
        phone=request.phone,
        password_hash=hash_password(request.password),
        role=UserRole(request.role),
        status=UserStatus.ACTIVE,
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return UserResponse.model_validate(user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> UserResponse:
    """
    Get single user by ID.
    
    Admin-only endpoint.
    
    Args:
        user_id: User ID (UUID)
        db: Database session
        current_user: Admin user
        
    Returns:
        UserResponse: User details
        
    Raises:
        HTTPException 404: User not found
    """
    # TODO: Implement get user
    # 1. Query user by ID
    # 2. Compute assigned_ghs from related GuestHouse records
    # 3. Return user response
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return UserResponse.model_validate(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    request: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> UserResponse:
    """
    Update user details.
    
    Admin-only endpoint.
    
    Args:
        user_id: User ID to update
        request: Update data (partial)
        db: Database session
        current_user: Admin user
        
    Returns:
        UserResponse: Updated user
        
    Raises:
        HTTPException 404: User not found
        HTTPException 409: Email already exists (if changing email)
    """
    # TODO: Implement update user
    # 1. Query user by ID
    # 2. If password provided, hash and update
    # 3. Update other fields
    # 4. Commit and return updated user
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    update_data = request.model_dump(exclude_unset=True)
    
    if "password" in update_data and update_data["password"]:
        update_data["password_hash"] = hash_password(update_data.pop("password"))
    else:
        update_data.pop("password", None)
    
    for key, value in update_data.items():
        setattr(user, key, value)
    
    db.commit()
    db.refresh(user)
    
    return UserResponse.model_validate(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """
    Soft-delete user (set status=inactive).
    
    Admin-only endpoint.
    
    Args:
        user_id: User ID to delete
        db: Database session
        current_user: Admin user
        
    Raises:
        HTTPException 404: User not found
        HTTPException 409: User is primary manager of active guest houses
        
    Note:
        Soft delete only - record remains in database with status=inactive
        Hard delete should only happen on specific request.
    """
    # TODO: Implement delete user
    # 1. Query user
    # 2. Check if user is primary manager of any active guest houses
    # 3. If yes, prevent deletion (409 Conflict)
    # 4. Otherwise, set status="inactive"
    # 5. Commit
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Check if user manages any active guest houses
    active_ghs = db.query(GuestHouseManager).filter(
        GuestHouseManager.user_id == user_id,
        GuestHouseManager.is_active == True,
    ).count()
    
    if active_ghs > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User is primary manager of {active_ghs} active guest house(s)",
        )
    
    user.status = UserStatus.INACTIVE
    db.commit()
