"""
Guest Houses router.

Endpoints for managing guest house properties.

Endpoints:
- GET /api/v1/guest-houses/ - List guest houses
- POST /api/v1/guest-houses/ - Create guest house
- GET /api/v1/guest-houses/{gh_id} - Get guest house details
- PUT /api/v1/guest-houses/{gh_id} - Update guest house
- DELETE /api/v1/guest-houses/{gh_id} - Delete guest house
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    GuestHouse,
    Booking,
    BookingStatus,
    UserRole,
    UserStatus,
    GuestHouseManager,
    City,
)
from app.schemas import (
    GuestHouseCreateRequest,
    GuestHouseUpdateRequest,
    GuestHouseResponse,
    GuestHouseListResponse,
)
from app.dependencies import get_current_admin_user, get_current_manager_user

router = APIRouter(prefix="/guest-houses", tags=["Guest Houses"])


@router.get("/", response_model=GuestHouseListResponse)
async def list_guest_houses(
    status_filter: Optional[str] = Query(None, alias="status"),
    city_id_filter: Optional[int] = Query(None, alias="city_id"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> GuestHouseListResponse:
    """
    List all guest houses with pagination and filters.
    
    Managers see only their assigned guest houses.
    Admins see all guest houses.
    
    Query Parameters:
        status: Filter by status (ACTIVE, INACTIVE)
        city_id: Filter by city ID
        page: Page number
        limit: Results per page
        
    Returns:
        GuestHouseListResponse: Paginated guest houses
    """
    # TODO: Implement list guest houses
    # 1. Build query with filters
    # 2. For managers: filter by manager_id
    # 3. Apply pagination
    # 4. Return paginated response
    
    query = db.query(GuestHouse)
    
    # Managers see only their properties
    if current_user.role == UserRole.MANAGER:
        # Filter by assigned guest houses
        assigned_ghs = db.query(GuestHouseManager.guest_house_id).filter(
            GuestHouseManager.user_id == current_user.id,
            GuestHouseManager.is_active == True,
        ).all()
        gh_ids = [gh[0] for gh in assigned_ghs]
        if gh_ids:
            query = query.filter(GuestHouse.id.in_(gh_ids))
        else:
            query = query.filter(False)  # No assigned guest houses
    
    if status_filter:
        query = query.filter(GuestHouse.status == status_filter)
    
    if city_id_filter:
        query = query.filter(GuestHouse.city_id == city_id_filter)
    
    total = query.count()
    offset = (page - 1) * limit
    ghs = query.offset(offset).limit(limit).all()
    
    return GuestHouseListResponse(
        total=total,
        page=page,
        limit=limit,
        data=[GuestHouseResponse.model_validate(gh) for gh in ghs],
    )


@router.post("/", response_model=GuestHouseResponse, status_code=status.HTTP_201_CREATED)
async def create_guest_house(
    request: GuestHouseCreateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> GuestHouseResponse:
    """
    Create new guest house.
    
    Admin-only.
    
    Args:
        request: Guest house creation data
        db: Database session
        current_user: Admin user
        
    Returns:
        GuestHouseResponse: Created guest house
        
    Raises:
        HTTPException 404: City not found
    """
    # TODO: Implement create guest house
    # 1. Verify city exists
    # 2. Create guest house record
    # 3. Return created guest house
    
    city = db.query(City).filter(City.id == request.city_id).first()
    
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found",
        )
    
    gh = GuestHouse(
        name=request.name,
        code=request.code,
        city_id=request.city_id,
        address=request.address,
        floors=request.floors,
        status="ACTIVE",
    )
    
    db.add(gh)
    db.commit()
    db.refresh(gh)
    
    return GuestHouseResponse.model_validate(gh)


@router.get("/{gh_id}", response_model=GuestHouseResponse)
async def get_guest_house(
    gh_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> GuestHouseResponse:
    """Get guest house details with room count."""
    # TODO: Implement get guest house
    
    gh = db.query(GuestHouse).filter(GuestHouse.id == gh_id).first()
    
    if not gh:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest house not found",
        )
    
    return GuestHouseResponse.model_validate(gh)


@router.put("/{gh_id}", response_model=GuestHouseResponse)
async def update_guest_house(
    gh_id: UUID,
    request: GuestHouseUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> GuestHouseResponse:
    """Update guest house details."""
    # TODO: Implement update guest house
    
    gh = db.query(GuestHouse).filter(GuestHouse.id == gh_id).first()
    
    if not gh:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest house not found",
        )
    
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(gh, key, value)
    
    db.commit()
    db.refresh(gh)
    
    return GuestHouseResponse.model_validate(gh)


@router.delete("/{gh_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_guest_house(
    gh_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """
    Soft-delete guest house.
    
    Raises HTTPException 409 if active bookings exist.
    """
    # TODO: Implement delete guest house
    
    gh = db.query(GuestHouse).filter(GuestHouse.id == gh_id).first()
    
    if not gh:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest house not found",
        )
    
    # Check for active bookings
    active_bookings = db.query(Booking).filter(
        Booking.gh_id == gh_id,
        Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN]),
    ).count()
    
    if active_bookings > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete guest house with active bookings",
        )
    
    gh.status = "inactive"
    db.commit()
