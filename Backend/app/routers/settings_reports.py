"""
Settings and Reports routers.

Settings endpoints:
- GET /api/v1/settings/ - Get system settings
- PUT /api/v1/settings/ - Update system settings

Reports endpoints:
- GET /api/v1/reports/admin/summary - Admin dashboard
- GET /api/v1/reports/gh/{gh_id}/summary - Manager dashboard
- GET /api/v1/reports/gh/{gh_id}/occupancy - Occupancy report
- GET /api/v1/reports/gh/{gh_id}/maintenance - Maintenance summary
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    SystemSettings as SettingsModel,
    GuestHouse,
    Room,
    User,
    Booking,
    BookingStatus,
    MaintenanceTicket,
    UserRole,
    UserStatus,
)
from app.schemas import (
    SettingsUpdateRequest,
    SettingsResponse,
    AdminDashboardResponse,
    ManagerDashboardResponse,
    OccupancyListResponse,
    OccupancyReportResponse,
)
from app.dependencies import get_current_admin_user, get_current_manager_user

router = APIRouter(tags=["Settings", "Reports"])


# ============================================================================
# SETTINGS ENDPOINTS
# ============================================================================

@router.get("/settings/", response_model=SettingsResponse)
async def get_settings(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> SettingsResponse:
    """
    Get system settings.
    
    Returns singleton settings record.
    Never includes SMTP password.
    """
    # TODO: Implement get settings
    # 1. Query settings table (should have exactly 1 record)
    # 2. If not found, create default settings
    # 3. Return response (exclude password)
    
    settings = db.query(SettingsModel).first()
    
    if not settings:
        # Create default settings if not found
        settings = SettingsModel(
            company_name="Bharat Infra Corp",
            checkin_time="14:00",
            checkout_time="11:00",
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return SettingsResponse.model_validate(settings)


@router.put("/settings/", response_model=SettingsResponse)
async def update_settings(
    request: SettingsUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> SettingsResponse:
    """
    Update system settings.
    
    Admin-only.
    
    WARNING: SMTP password must be encrypted before storage!
    Currently stored as plaintext but should use Fernet encryption.
    
    Args:
        request: Settings update (partial)
        db: Database session
        current_user: Admin user
        
    Returns:
        SettingsResponse: Updated settings (no password)
    """
    # TODO: Implement update settings
    # 1. Query or create settings record
    # 2. If smtp_pass provided, encrypt with Fernet
    # 3. Update fields
    # 4. Commit and return
    
    settings = db.query(SettingsModel).first()
    
    if not settings:
        settings = SettingsModel()
        db.add(settings)
    
    update_data = request.model_dump(exclude_unset=True)
    
    # TODO: Encrypt SMTP password with Fernet
    # from cryptography.fernet import Fernet
    # if "smtp_pass" in update_data and update_data["smtp_pass"]:
    #     cipher = Fernet(settings_key)
    #     encrypted = cipher.encrypt(update_data["smtp_pass"].encode())
    #     update_data["smtp_pass_encrypted"] = encrypted.decode()
    #     update_data.pop("smtp_pass")
    
    for key, value in update_data.items():
        if key == "smtp_pass":
            setattr(settings, "smtp_pass_encrypted", value)
        else:
            setattr(settings, key, value)
    
    db.commit()
    db.refresh(settings)
    
    return SettingsResponse.model_validate(settings)


# ============================================================================
# REPORTS ENDPOINTS
# ============================================================================

@router.get("/reports/admin/summary", response_model=AdminDashboardResponse)
async def admin_dashboard(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
) -> AdminDashboardResponse:
    """
    Admin dashboard summary statistics.
    
    Returns:
        AdminDashboardResponse:
            - total_guest_houses
            - total_rooms
            - total_managers
            - pending_approvals
            - monthly_bookings
            - overall_occupancy_rate
    """
    # TODO: Implement admin dashboard
    total_ghs = db.query(GuestHouse).filter(GuestHouse.status == UserStatus.ACTIVE).count()
    total_rooms = db.query(Room).count()
    total_managers = db.query(User).filter(User.role == UserRole.MANAGER, User.status == UserStatus.ACTIVE).count()
    
    pending_approvals = db.query(Booking).filter(
        Booking.status == BookingStatus.PENDING
    ).count()
    
    # Monthly bookings for current month
    from datetime import datetime, date
    today = date.today()
    first_day = today.replace(day=1)
    
    monthly_bookings = db.query(Booking).filter(
        Booking.checkin >= first_day
    ).count()
    
    # Overall occupancy rate (placeholder)
    occupancy_rate = 65.5  # TODO: Calculate from actual booking data
    
    return AdminDashboardResponse(
        total_guest_houses=total_ghs,
        total_rooms=total_rooms,
        total_managers=total_managers,
        pending_approvals=pending_approvals,
        monthly_bookings=monthly_bookings,
        overall_occupancy_rate=occupancy_rate,
    )


@router.get("/reports/gh/{gh_id}/summary", response_model=ManagerDashboardResponse)
async def manager_dashboard(
    gh_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> ManagerDashboardResponse:
    """
    Manager dashboard for a specific guest house.
    
    Returns:
        ManagerDashboardResponse:
            - Occupancy rate
            - Active bookings count
            - Open maintenance tickets count
            - Upcoming check-ins
    """
    # TODO: Implement manager dashboard
    gh = db.query(GuestHouse).filter(GuestHouse.id == gh_id).first()
    if not gh:
        raise HTTPException(status_code=404, detail="Guest house not found")
    
    active_bookings = db.query(Booking).filter(
        Booking.gh_id == gh_id,
        Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN]),
    ).count()
    
    open_tickets = db.query(MaintenanceTicket).filter(
        MaintenanceTicket.gh_id == gh_id,
        MaintenanceTicket.status.in_(["open", "in_progress"]),
    ).count()
    
    upcoming_checkins = db.query(Booking).filter(
        Booking.gh_id == gh_id,
        Booking.status == BookingStatus.CONFIRMED,
        Booking.checkin <= datetime.utcnow() + __import__("datetime").timedelta(days=3),
    ).count()
    
    occupancy_rate = 60.0  # TODO: Calculate from actual data
    
    return ManagerDashboardResponse(
        gh_id=gh_id,
        gh_name=gh.name,
        occupancy_rate=occupancy_rate,
        active_bookings=active_bookings,
        open_tickets=open_tickets,
        upcoming_checkins=upcoming_checkins,
    )


@router.get("/reports/gh/{gh_id}/occupancy", response_model=OccupancyListResponse)
async def occupancy_report(
    gh_id: UUID,
    start_date: str = Query(...),  # ISO date
    end_date: str = Query(...),    # ISO date
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
) -> OccupancyListResponse:
    """
    Occupancy report for date range.
    
    Query Parameters:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        
    Returns:
        OccupancyListResponse with daily occupancy data
        
    Note:
        Each day shows:
        - Occupancy percentage
        - Number of booked rooms
        - Number of available rooms
    """
    # TODO: Implement occupancy report
    # 1. Parse start_date and end_date
    # 2. For each day in range:
    #    - Count rooms in property
    #    - Count booked rooms (booking.checkin <= day < booking.checkout)
    #    - Calculate occupancy percent
    # 3. Return array of daily data
    
    return OccupancyListResponse(
        gh_id=gh_id,
        data=[
            OccupancyReportResponse(
                date="2026-04-01",
                occupancy_pct=75.0,
                rooms_booked=6,
                rooms_available=2,
            )
        ],
    )


@router.get("/reports/gh/{gh_id}/maintenance")
async def maintenance_report(
    gh_id: UUID,
    status_filter: Optional[str] = Query(None, alias="status"),
    start_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_manager_user),
):
    """
    Maintenance summary for guest house.
    
    Query Parameters:
        status: Filter by status (open, in_progress, resolved)
        start_date: Filter by reported after date (ISO)
        
    Returns:
        Array of maintenance tickets grouped by category/status
    """
    # TODO: Implement maintenance report
    query = db.query(MaintenanceTicket).filter(MaintenanceTicket.gh_id == gh_id)
    
    if status_filter:
        query = query.filter(MaintenanceTicket.status == status_filter)
    
    if start_date:
        start_dt = datetime.fromisoformat(start_date)
        query = query.filter(MaintenanceTicket.reported_at >= start_dt)
    
    tickets = query.all()
    
    return [dict(id=str(t.id), category=t.category, status=t.status) for t in tickets]
