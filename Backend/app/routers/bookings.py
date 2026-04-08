"""
Bookings router.

Endpoints for guest house bookings.

Endpoints:
- GET /api/v1/bookings/ - List bookings
- POST /api/v1/bookings/ - Create booking
- GET /api/v1/bookings/{booking_id} - Get booking details
- PUT /api/v1/bookings/{booking_id}/status - Update booking status
- DELETE /api/v1/bookings/{booking_id} - Cancel booking
"""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.config.settings import get_settings
from app.models import (
    Booking,
    BookingGuest,
    RoomSection,
    RoomStatus,
    BookingStatus,
    Guest,
    SectionStatus,
    BookingSectionAllocation,
)
from app.schemas import (
    BookingCreateRequest,
    BookingStatusUpdateRequest,
    BookingResponse,
    BookingListResponse,
)
from app.utils.security import create_access_token
from app.dependencies import get_current_manager_user, get_current_admin_user

router = APIRouter(prefix="/bookings", tags=["Bookings"])
settings = get_settings()


@router.get("/", response_model=BookingListResponse)
async def list_bookings(
    guest_house_id: UUID = Query(None, alias="gh_id"),
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = None,
    sort: str = Query("date_desc"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> BookingListResponse:
    """
    List bookings with filters and pagination.
    
    Query Parameters:
        guest_house_id: Filter by guest house
        status: Filter by status (PENDING, CONFIRMED, etc.)
        search: Search booking ref or guest name
        sort: Sort by date_desc (default) or date_asc
        page: Page number
        limit: Results per page
    """
    # TODO: Implement list bookings
    query = db.query(Booking)
    
    if guest_house_id:
        query = query.filter(Booking.guest_house_id == guest_house_id)
    
    if status_filter:
        query = query.filter(Booking.status == status_filter)
    
    if search:
        query = query.filter(
            (Booking.ref.ilike(f"%{search}%")) |
            (BookingGuest.name.ilike(f"%{search}%"))
        )
    
    if sort == "date_asc":
        query = query.order_by(Booking.checkin_at.asc())
    else:
        query = query.order_by(Booking.checkin_at.desc())
    
    total = query.count()
    offset = (page - 1) * limit
    bookings = query.offset(offset).limit(limit).all()
    
    return BookingListResponse(
        total=total,
        page=page,
        limit=limit,
        data=[BookingResponse.model_validate(b) for b in bookings],
    )


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    request: BookingCreateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> BookingResponse:
    """
    Create new booking with multi-guest allocation.
    
    Sets booking to pending status with auto-expiration timestamp.
    Auto-rejects if not confirmed within booking_expiry_hours.
    
    Args:
        request: Booking details with guest array
        db: Database session
        current_user: Manager user
        
    Returns:
        BookingResponse: Created booking
        
    Raises:
        HTTPException 400: Invalid date range or guest allocation
        HTTPException 409: Section already booked for dates
    """
    # TODO: Implement create booking
    # 1. Generate unique booking reference
    # 2. Verify all sections are available for date range
    # 3. Create booking record with pending status
    # 4. Calculate and set pending_expires_at timestamp
    # 5. Create booking guest records with room/section allocation
    # 6. Update sections to pending_approval status
    # 7. Return booking response
    
    # Generate booking ref: GH-YEAR-UUID8CHARS
    import uuid as uuid_lib
    year = datetime.now().year
    ref = f"GH-{year}-{uuid_lib.uuid4().hex[:8].upper()}"
    
    # Calculate pending expiration
    pending_expires_at = datetime.utcnow() + timedelta(hours=settings.BOOKING_EXPIRY_HOURS)
    
    booking = Booking(
        ref=ref,
        guest_house_id=request.guest_house_id,
        created_by=current_user.id,
        checkin_at=request.checkin_at,
        checkout_at=request.checkout_at,
        nights=request.nights,
        status=BookingStatus.PENDING,
        pending_expires_at=pending_expires_at,
        purpose=request.purpose,
        occupancy_type=request.occupancy_type,
        pickup=request.pickup,
        drop=request.drop,
    )
    
    db.add(booking)
    db.flush()
    
    # Add guests and allocate sections
    for guest_request in request.guests:
        # Create or get guest profile
        guest = db.query(Guest).filter(
            Guest.email == guest_request.email
        ).first()
        
        if not guest:
            guest = Guest(
                name=guest_request.name,
                phone=guest_request.phone,
                email=guest_request.email,
                gender=guest_request.gender,
                guest_type=guest_request.type,
                emp_id=guest_request.emp_id,
                company=guest_request.company,
            )
            db.add(guest)
            db.flush()
        
        # Create booking guest with section allocation
        booking_guest = BookingGuest(
            booking_id=booking.id,
            guest_id=guest.id,
            room_section_id=guest_request.room_section_id,
        )
        db.add(booking_guest)
        
        # Create section allocation record
        sec_alloc = BookingSectionAllocation(
            booking_id=booking.id,
            room_section_id=guest_request.room_section_id,
            start_at=request.checkin_at,
            end_at=request.checkout_at,
            status=SectionStatus.BOOKED,
        )
        db.add(sec_alloc)
    
    db.commit()
    db.refresh(booking)
    
    return BookingResponse.model_validate(booking)


@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> BookingResponse:
    """Get booking details with guest information."""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return BookingResponse.model_validate(booking)


@router.put("/{booking_id}/status", response_model=BookingResponse)
async def update_booking_status(
    booking_id: UUID,
    request: BookingStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> BookingResponse:
    """
    Update booking status (state machine transitions).
    
    Supported transitions:
        pending → confirmed, rejected, cancelled
        confirmed → checked_in, cancelled
        checked_in → completed, cancelled
        
    Args:
        booking_id: Booking to update
        request: New status and optional details
        db: Database session
        current_user: Admin user
        
    Returns:
        BookingResponse: Updated booking
        
    Note:
        - rejection_reason required when transitioning to rejected
        - actual_checkin required when transitioning to checked_in
        - actual_checkout required when transitioning to completed
        - Section statuses are updated based on transition
    """
    # TODO: Implement update booking status
    # 1. Query booking
    # 2. Verify status transition is valid
    # 3. Validate required fields based on transition
    # 4. Update section statuses accordingly
    # 5. If transitioning to checked_in from checked_out: create auto-cleaning ticket
    # 6. Commit and return
    
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # TODO: Validate state transition
    booking.status = request.status
    
    if request.rejection_reason:
        booking.rejection_reason = request.rejection_reason
    
    if request.actual_checkin:
        booking.actual_checkin = request.actual_checkin
    
    if request.actual_checkout:
        booking.actual_checkout = request.actual_checkout
    
    db.commit()
    db.refresh(booking)
    
    return BookingResponse.model_validate(booking)


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_booking(
    booking_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
):
    """Cancel booking and release allocated sections."""
    # TODO: Implement cancel booking
    
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Release sections back to available
    sections = db.query(RoomSection).join(
        BookingGuest, BookingGuest.allocated_section == RoomSection.section_id
    ).filter(BookingGuest.booking_id == booking_id).all()
    
    for section in sections:
        section.status = RoomStatus.AVAILABLE
        section.guest_name = None
        section.booking_ref = None
    
    booking.status = BookingStatus.CANCELLED
    db.commit()
