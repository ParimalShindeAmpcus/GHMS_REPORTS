"""
Maintenance router.

Endpoints for maintenance ticket management.

Endpoints:
- GET /api/v1/maintenance/ - List tickets
- POST /api/v1/maintenance/ - Create ticket
- GET /api/v1/maintenance/{ticket_id} - Get ticket details
- PUT /api/v1/maintenance/{ticket_id} - Update ticket
- POST /api/v1/maintenance/{ticket_id}/resolve - Resolve ticket
- DELETE /api/v1/maintenance/{ticket_id} - Delete ticket
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MaintenanceTicket, RoomSection, RoomStatus
from app.schemas import (
    MaintenanceCreateRequest,
    MaintenanceUpdateRequest,
    MaintenanceResolveRequest,
    MaintenanceResponse,
    MaintenanceListResponse,
)
from app.dependencies import get_current_manager_user, get_current_admin_user

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])


@router.get("/", response_model=MaintenanceListResponse)
async def list_tickets(
    guest_house_id: UUID = Query(None, alias="gh_id"),
    status_filter: Optional[str] = Query(None, alias="status"),
    category_filter: Optional[str] = Query(None, alias="category"),
    priority_filter: Optional[str] = Query(None, alias="priority"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> MaintenanceListResponse:
    """
    List maintenance tickets with filters.
    
    Query Parameters:
        guest_house_id: Filter by guest house
        status: Filter by status (OPEN, IN_PROGRESS, RESOLVED)
        category: Filter by category
        priority: Filter by priority (LOW, MEDIUM, HIGH)
        page: Page number
        limit: Results per page
    """
    # TODO: Implement list tickets
    query = db.query(MaintenanceTicket)
    
    if guest_house_id:
        query = query.filter(MaintenanceTicket.guest_house_id == guest_house_id)
    
    if status_filter:
        query = query.filter(MaintenanceTicket.status == status_filter)
    
    if category_filter:
        query = query.filter(MaintenanceTicket.category == category_filter)
    
    if priority_filter:
        query = query.filter(MaintenanceTicket.priority == priority_filter)
    
    query = query.order_by(MaintenanceTicket.reported_at.desc())
    
    total = query.count()
    offset = (page - 1) * limit
    tickets = query.offset(offset).limit(limit).all()
    
    return MaintenanceListResponse(
        total=total,
        page=page,
        limit=limit,
        data=[MaintenanceResponse.model_validate(t) for t in tickets],
    )


@router.post("/", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    request: MaintenanceCreateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> MaintenanceResponse:
    """
    Create maintenance ticket.
    
    Sets room section to maintenance status, blocking new bookings
    for that section until resolved.
    
    Args:
        request: Ticket creation data
        db: Database session
        current_user: Manager user
        
    Returns:
        MaintenanceResponse: Created ticket
    """
    # TODO: Implement create ticket
    ticket = MaintenanceTicket(
        guest_house_id=request.guest_house_id,
        room_id=request.room_id,
        room_section_id=request.room_section_id,
        category=request.category,
        priority=request.priority,
        description=request.description,
        block_bookings=request.block_bookings,
        reported_by=current_user.id,
    )
    
    db.add(ticket)
    db.flush()
    
    # Set section to maintenance status if provided
    if request.room_section_id:
        section = db.query(RoomSection).filter(
            RoomSection.id == request.room_section_id,
        ).first()
        
        if section:
            section.status = RoomStatus.MAINTENANCE
    
    db.commit()
    db.refresh(ticket)
    
    return MaintenanceResponse.model_validate(ticket)


@router.get("/{ticket_id}", response_model=MaintenanceResponse)
async def get_ticket(
    ticket_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> MaintenanceResponse:
    """Get maintenance ticket details."""
    ticket = db.query(MaintenanceTicket).filter(MaintenanceTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    return MaintenanceResponse.model_validate(ticket)


@router.put("/{ticket_id}", response_model=MaintenanceResponse)
async def update_ticket(
    ticket_id: UUID,
    request: MaintenanceUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> MaintenanceResponse:
    """Update ticket status or details."""
    # TODO: Implement update ticket
    ticket = db.query(MaintenanceTicket).filter(MaintenanceTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    update_data = request.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(ticket, key, value)
    
    db.commit()
    db.refresh(ticket)
    
    return MaintenanceResponse.model_validate(ticket)


@router.post("/{ticket_id}/resolve", response_model=MaintenanceResponse)
async def resolve_ticket(
    ticket_id: UUID,
    request: MaintenanceResolveRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> MaintenanceResponse:
    """
    Resolve maintenance ticket.
    
    Sets section back to available status.
    Calculates resolution time for SLA tracking.
    
    Args:
        ticket_id: Ticket to resolve
        request: Resolution details
        db: Database session
        current_user: Manager user
        
    Returns:
        MaintenanceResponse: Resolved ticket
    """
    # TODO: Implement resolve ticket
    ticket = db.query(MaintenanceTicket).filter(MaintenanceTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    resolved_at = request.resolved_at or datetime.utcnow()
    ticket.resolved_at = resolved_at
    ticket.resolution_hours = (resolved_at - ticket.reported_at).total_seconds() / 3600
    ticket.resolution_note = request.resolution_note
    ticket.status = "resolved"
    
    # Set section back to available
    section = db.query(RoomSection).filter(
        RoomSection.room_id == ticket.room_id,
        RoomSection.section_id == ticket.section_id,
    ).first()
    
    if section:
        section.status = RoomStatus.AVAILABLE
        section.guest_name = None
        section.booking_ref = None
    
    db.commit()
    db.refresh(ticket)
    
    return MaintenanceResponse.model_validate(ticket)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(
    ticket_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Delete ticket (only if status=open)."""
    ticket = db.query(MaintenanceTicket).filter(MaintenanceTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if ticket.status != "open":
        raise HTTPException(status_code=409, detail="Can only delete open tickets")
    
    db.delete(ticket)
    db.commit()
