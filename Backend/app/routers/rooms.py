"""
Rooms and Room Sections routers.

Endpoints:
- GET /api/v1/rooms/ - List rooms
- POST /api/v1/rooms/ - Create room
- GET /api/v1/rooms/{room_id} - Get room details
- PUT /api/v1/rooms/{room_id} - Update room
- DELETE /api/v1/rooms/{room_id} - Delete room
- GET /api/v1/rooms/grid - Get rooms for layout canvas
- GET /api/v1/rooms/availability - Check room availability
- POST/PATCH/DELETE /api/v1/room-sections/ - Manage sections
"""

from typing import Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Room, RoomSection, RoomStatus, BedType
from app.schemas import (
    RoomCreateRequest,
    RoomUpdateRequest,
    RoomResponse,
    RoomListResponse,
    RoomAvailabilityResponse,
    RoomSectionCreateRequest,
    RoomSectionUpdateRequest,
    RoomSectionResponse,
)
from app.dependencies import get_current_manager_user, get_current_admin_user

router = APIRouter(tags=["Rooms"])


@router.get("/rooms/", response_model=RoomListResponse)
async def list_rooms(
    guest_house_id: UUID = Query(..., alias="gh_id"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> RoomListResponse:
    """List rooms for a guest house."""
    # TODO: Implement list rooms
    query = db.query(Room).filter(Room.guest_house_id == guest_house_id)
    total = query.count()
    offset = (page - 1) * limit
    rooms = query.offset(offset).limit(limit).all()
    
    return RoomListResponse(
        total=total,
        page=page,
        limit=limit,
        data=[RoomResponse.model_validate(r) for r in rooms],
    )


@router.post("/rooms/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(
    request: RoomCreateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> RoomResponse:
    """Create new room and auto-generate sections based on bhk_count."""
    # TODO: Implement create room
    # 1. Create room record
    # 2. Auto-generate sections (A, B, C) based on bhk_count
    # 3. Return created room
    
    room = Room(
        guest_house_id=request.guest_house_id,
        room_number=request.room_number,
        floor=request.floor,
        grid_x=request.grid_x,
        grid_y=request.grid_y,
        bhk_count=request.bhk_count,
        room_type=request.room_type,
        gender_type=request.gender_type,
        capacity=request.capacity,
        bed_number=request.bed_number,
    )
    
    db.add(room)
    db.flush()
    
    # Auto-generate sections
    section_labels = ["A", "B", "C"][:request.bhk_count]
    for i, section_key in enumerate(section_labels):
        section = RoomSection(
            room_id=room.id,
            section_key=section_key,
            label=f"Section {section_key}",
            bed_type=BedType.SINGLE,
        )
        db.add(section)
    
    db.commit()
    db.refresh(room)
    
    return RoomResponse.model_validate(room)


@router.get("/rooms/{room_id}", response_model=RoomResponse)
async def get_room(
    room_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> RoomResponse:
    """Get room details with sections."""
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return RoomResponse.model_validate(room)


@router.put("/rooms/{room_id}", response_model=RoomResponse)
async def update_room(
    room_id: UUID,
    request: RoomUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> RoomResponse:
    """Update room details."""
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(room, key, value)
    
    db.commit()
    db.refresh(room)
    
    return RoomResponse.model_validate(room)


@router.delete("/rooms/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_room(
    room_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Delete room (only if no occupied sections)."""
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Check if any section is not available
    occupied = db.query(RoomSection).filter(
        RoomSection.room_id == room_id,
        RoomSection.status != RoomStatus.AVAILABLE,
    ).count()
    
    if occupied > 0:
        raise HTTPException(status_code=409, detail="Cannot delete room with occupied sections")
    
    db.delete(room)
    db.commit()


@router.get("/rooms/grid", response_model=list)
async def get_room_grid(
    guest_house_id: UUID = Query(..., alias="gh_id"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
):
    """Get rooms with grid coordinates for layout canvas."""
    # TODO: Implement get room grid
    rooms = db.query(Room).filter(Room.guest_house_id == guest_house_id).all()
    return [
        {
            "id": str(r.id),
            "number": r.room_number,
            "grid_x": r.grid_x,
            "grid_y": r.grid_y,
            "floor": r.floor,
        }
        for r in rooms
    ]


@router.get("/rooms/availability", response_model=list)
async def check_availability(
    gh_id: UUID = Query(...),
    checkin: datetime = Query(...),
    checkout: datetime = Query(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
):
    """Check room availability for date range."""
    # TODO: Implement availability check
    # 1. Query bookings with status IN (pending, confirmed, checked_in)
    # 2. Check for date range overlap
    # 3. Get sections that don't conflict
    # 4. Return available rooms/sections
    
    return []


# ============================================================================
# ROOM SECTIONS ENDPOINTS
# ============================================================================

@router.post("/room-sections/", response_model=RoomSectionResponse, status_code=status.HTTP_201_CREATED)
async def create_section(
    request: RoomSectionCreateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> RoomSectionResponse:
    """Create room section."""
    section = RoomSection(
        room_id=request.room_id,
        section_id=request.section_id,
        label=request.label,
        bed_type=request.bed_type,
    )
    
    db.add(section)
    db.commit()
    db.refresh(section)
    
    return RoomSectionResponse.model_validate(section)


@router.patch("/room-sections/{section_id}", response_model=RoomSectionResponse)
async def update_section(
    section_id: UUID,
    request: RoomSectionUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> RoomSectionResponse:
    """Update room section."""
    section = db.query(RoomSection).filter(RoomSection.id == section_id).first()
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(section, key, value)
    
    db.commit()
    db.refresh(section)
    
    return RoomSectionResponse.model_validate(section)


@router.delete("/room-sections/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_section(
    section_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Delete room section (only if available)."""
    section = db.query(RoomSection).filter(RoomSection.id == section_id).first()
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    if section.status != RoomStatus.AVAILABLE:
        raise HTTPException(status_code=409, detail="Cannot delete non-available section")
    
    db.delete(section)
    db.commit()
