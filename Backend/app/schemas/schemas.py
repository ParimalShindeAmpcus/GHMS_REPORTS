"""
Pydantic schemas for request/response validation.

These schemas validate API inputs and standardize outputs.
Never expose sensitive fields like password hashes in responses.

Schemas are organized by domain:
- Auth schemas
- User/Manager schemas
- Guest House schemas
- Room schemas
- Room Section schemas
- Booking schemas
- Guest schemas
- Maintenance schemas
- Settings schemas
"""

from datetime import datetime
from typing import Optional, List
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ============================================================================
# AUTH SCHEMAS
# ============================================================================

class LoginRequest(BaseModel):
    """
    Login request payload.
    
    Attributes:
        email: User email address
        password: Plaintext password (verified against bcrypt hash on backend)
    """
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """
    JWT token response after successful login or refresh.
    
    Attributes:
        access_token: JWT access token (expires in 8 hours)
        refresh_token: JWT refresh token (expires in 7 days)
        token_type: Always "bearer"
        expires_in: Access token expiration time in seconds
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 28800  # 8 hours


class RefreshTokenRequest(BaseModel):
    """
    Refresh token request to get new access token.
    
    Attributes:
        refresh_token: Valid refresh token from previous login/refresh
    """
    refresh_token: str


class CurrentUserResponse(BaseModel):
    """
    Current authenticated user information.
    
    Never includes password_hash.
    """
    id: UUID
    name: str
    email: EmailStr
    emp_id: str
    phone: str
    role: str
    status: str


# ============================================================================
# USER / MANAGER SCHEMAS
# ============================================================================

class UserCreateRequest(BaseModel):
    """
    Create manager user request.
    
    Attributes:
        name: Full name
        emp_id: Employee ID (unique)
        email: Email address (unique)
        phone: Phone number
        password: Plaintext password (will be bcrypt hashed by backend)
        role: "admin" or "manager"
    """
    name: str = Field(..., min_length=1, max_length=255)
    emp_id: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=20)
    password: str = Field(..., min_length=8)
    role: str = Field(..., pattern="^(admin|manager)$")


class UserUpdateRequest(BaseModel):
    """
    Update manager user request.
    
    All fields optional for partial updates.
    If password is provided, it will be bcrypt hashed.
    """
    name: Optional[str] = None
    phone: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8)
    status: Optional[str] = None


class UserResponse(BaseModel):
    """
    Manager user response.
    
    Never includes password_hash.
    includes computed assignedGHs array.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    name: str
    emp_id: str
    email: EmailStr
    phone: str
    role: str
    status: str
    assigned_ghs: List[UUID] = Field(default_factory=list)  # Computed from GuestHouse.manager_id
    created_at: datetime
    updated_at: datetime


class UserListResponse(BaseModel):
    """Paginated list response for users."""
    total: int
    page: int
    limit: int
    data: List[UserResponse]


# ============================================================================
# GUEST HOUSE SCHEMAS
# ============================================================================

class GuestHouseCreateRequest(BaseModel):
    """
    Create guest house request.
    
    Attributes:
        name: Property name
        city: City location
        address: Full address
        floors: Number of floors
        manager_id: FK to manager user (must have role=manager)
    """
    name: str = Field(..., min_length=1, max_length=255)
    city: str = Field(..., min_length=1, max_length=100)
    address: str = Field(..., min_length=1)
    floors: int = Field(..., ge=1, le=10)
    manager_id: UUID


class GuestHouseUpdateRequest(BaseModel):
    """Update guest house request (partial)."""
    name: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    floors: Optional[int] = None
    manager_id: Optional[UUID] = None
    status: Optional[str] = None


class GuestHouseResponse(BaseModel):
    """
    Guest house response.
    
    Includes room count and manager info.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    name: str
    city: str
    address: str
    floors: int
    manager_id: UUID
    status: str
    room_count: Optional[int] = 0
    created_at: datetime
    updated_at: datetime


class GuestHouseListResponse(BaseModel):
    """Paginated list response for guest houses."""
    total: int
    page: int
    limit: int
    data: List[GuestHouseResponse]


# ============================================================================
# ROOM SCHEMAS
# ============================================================================

class RoomCreateRequest(BaseModel):
    """
    Create room request.
    
    Attributes:
        gh_id: Guest house to add room to
        number: Room number (e.g., "101", "G01")
        floor: Floor number
        grid_x, grid_y: Layout canvas coordinates
        bhk_count: 1 (single) to 3 (triple)
        amenities: List of amenities (e.g., ["WiFi", "AC", "TV"])
    """
    gh_id: UUID
    number: str = Field(..., min_length=1, max_length=20)
    floor: int = Field(..., ge=1)
    grid_x: int = Field(default=0, ge=0)
    grid_y: int = Field(default=0, ge=0)
    bhk_count: int = Field(default=1, ge=1, le=3)
    amenities: Optional[List[str]] = None


class RoomUpdateRequest(BaseModel):
    """Update room request (partial)."""
    number: Optional[str] = None
    floor: Optional[int] = None
    grid_x: Optional[int] = None
    grid_y: Optional[int] = None
    bhk_count: Optional[int] = None
    amenities: Optional[List[str]] = None


class RoomResponse(BaseModel):
    """
    Room response with sections.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    gh_id: UUID
    number: str
    floor: int
    grid_x: int
    grid_y: int
    bhk_count: int
    amenities: Optional[List[str]] = None
    created_at: datetime


class RoomListResponse(BaseModel):
    """Paginated list response for rooms."""
    total: int
    page: int
    limit: int
    data: List[RoomResponse]


class RoomAvailabilityResponse(BaseModel):
    """Response for room availability check."""
    room_id: UUID
    number: str
    available_sections: List[str]  # Section IDs that are available


# ============================================================================
# ROOM SECTION SCHEMAS
# ============================================================================

class RoomSectionCreateRequest(BaseModel):
    """
    Create room section request.
    
    Attributes:
        room_id: Parent room
        section_id: Section label ("A", "B", "C")
        label: Display name
        bed_type: "single", "double", or "twin"
    """
    room_id: UUID
    section_id: str = Field(..., min_length=1, max_length=20)
    label: str = Field(..., min_length=1, max_length=100)
    bed_type: str = Field(..., pattern="^(single|double|twin)$")


class RoomSectionUpdateRequest(BaseModel):
    """Update room section request (partial)."""
    label: Optional[str] = None
    bed_type: Optional[str] = None
    status: Optional[str] = None


class RoomSectionResponse(BaseModel):
    """
    Room section response.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    room_id: UUID
    section_id: str
    label: str
    bed_type: str
    status: str
    guest_name: Optional[str] = None
    booking_ref: Optional[str] = None
    created_at: datetime


# ============================================================================
# BOOKING SCHEMAS
# ============================================================================

class BookingGuestCreateRequest(BaseModel):
    """
    Guest record in a booking request.
    
    Attributes:
        name: Guest name
        phone: Contact phone
        email: Email address
        company: Company/organization
        type: "employee" or "visitor"
        emp_id: Employee ID (if employee)
        gender: Gender
        allocated_room: Room ID to allocate
        allocated_section: Section ID ("A", "B", "C")
        pickup: Pickup location/details (optional)
        drop: Drop location/details (optional)
    """
    name: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=20)
    email: EmailStr
    company: str = Field(..., max_length=255)
    type: str = Field(..., pattern="^(employee|visitor)$")
    emp_id: Optional[str] = None
    gender: str = Field(..., pattern="^(male|female|other)$")
    allocated_room: UUID
    allocated_section: str  # "A", "B", "C"
    pickup_location: Optional[str] = None
    pickup_date: Optional[str] = None  # ISO date
    pickup_time: Optional[str] = None  # HH:MM
    drop_location: Optional[str] = None
    drop_date: Optional[str] = None  # ISO date
    drop_time: Optional[str] = None  # HH:MM


class BookingCreateRequest(BaseModel):
    """
    Create booking request.
    
    Attributes:
        gh_id: Target guest house
        checkin: Check-in datetime (ISO format)
        checkout: Check-out datetime (ISO format)
        nights: Number of nights
        purpose: Trip purpose
        occupancy_type: "corporate", "personal", or "other"
        guests: Array of booking guests
        pickup, drop: Logistics flags
    """
    gh_id: UUID
    checkin: datetime
    checkout: datetime
    nights: int = Field(..., ge=1)
    purpose: str = Field(..., max_length=255)
    occupancy_type: str = Field(..., pattern="^(corporate|personal|other)$")
    guests: List[BookingGuestCreateRequest]
    pickup: bool = False
    drop: bool = False


class BookingStatusUpdateRequest(BaseModel):
    """
    Update booking status request.
    
    Attributes:
        status: Target status (must be valid state transition)
        rejection_reason: Required if transitioning to rejected
        actual_checkin: Required if transitioning to checked_in
        actual_checkout: Required if transitioning to completed
    """
    status: str
    rejection_reason: Optional[str] = None
    actual_checkin: Optional[datetime] = None
    actual_checkout: Optional[datetime] = None


class BookingGuestResponse(BaseModel):
    """Booking guest response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    name: str
    phone: str
    email: EmailStr
    company: str
    type: str
    emp_id: Optional[str] = None
    gender: str
    allocated_room: Optional[UUID] = None
    allocated_section: Optional[str] = None
    created_at: datetime


class BookingResponse(BaseModel):
    """
    Booking response with full details.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    ref: str
    gh_id: UUID
    checkin: datetime
    checkout: datetime
    nights: int
    status: str
    actual_checkin: Optional[datetime] = None
    actual_checkout: Optional[datetime] = None
    pending_expires_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    purpose: str
    occupancy_type: str
    pickup: bool
    drop: bool
    email_sent: bool
    guests: List[BookingGuestResponse]
    created_at: datetime
    updated_at: datetime


class BookingListResponse(BaseModel):
    """Paginated list response for bookings."""
    total: int
    page: int
    limit: int
    data: List[BookingResponse]


# ============================================================================
# MAINTENANCE SCHEMAS
# ============================================================================

class MaintenanceCreateRequest(BaseModel):
    """
    Create maintenance ticket request.
    
    Attributes:
        gh_id: Guest house
        room_id: Room with issue
        section_id: Section ID ("A", "B", "C")
        floor: Floor number
        category: Issue category
        priority: Urgency (Low, Medium, High)
        description: Issue details
    """
    gh_id: UUID
    room_id: UUID
    section_id: str
    floor: int
    category: str
    priority: str = Field(..., pattern="^(Low|Medium|High)$")
    description: str = Field(..., min_length=1)


class MaintenanceUpdateRequest(BaseModel):
    """Update maintenance ticket request (partial)."""
    status: Optional[str] = None
    priority: Optional[str] = None
    description: Optional[str] = None


class MaintenanceResolveRequest(BaseModel):
    """
    Resolve maintenance ticket request.
    
    Attributes:
        resolution_note: Details of resolution
        resolved_at: Timestamp of resolution
    """
    resolution_note: str
    resolved_at: Optional[datetime] = None


class MaintenanceResponse(BaseModel):
    """
    Maintenance ticket response.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    gh_id: UUID
    room_id: UUID
    section_id: str
    floor: int
    category: str
    priority: str
    description: str
    status: str
    reported_at: datetime
    resolved_at: Optional[datetime] = None
    resolution_hours: Optional[float] = None
    resolution_note: Optional[str] = None
    created_at: datetime


class MaintenanceListResponse(BaseModel):
    """Paginated list response for maintenance tickets."""
    total: int
    page: int
    limit: int
    data: List[MaintenanceResponse]


# ============================================================================
# SETTINGS SCHEMAS
# ============================================================================

class SettingsUpdateRequest(BaseModel):
    """
    Update system settings request (partial).
    
    WARNING: SMTP password must be encrypted before storage!
    """
    company_name: Optional[str] = None
    checkin_time: Optional[str] = None  # HH:MM
    checkout_time: Optional[str] = None  # HH:MM
    cleaning_buffer_mins: Optional[int] = None
    booking_expiry_hours: Optional[int] = None
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_user: Optional[str] = None
    smtp_pass: Optional[str] = None  # Will be encrypted on backend
    smtp_from_email: Optional[str] = None
    dos_and_donts: Optional[str] = None


class SettingsResponse(BaseModel):
    """
    System settings response.
    
    Never includes SMTP password in response!
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    company_name: str
    checkin_time: str  # HH:MM
    checkout_time: str  # HH:MM
    cleaning_buffer_mins: int
    booking_expiry_hours: int
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_user: Optional[str] = None
    smtp_from_email: Optional[str] = None
    dos_and_donts: Optional[str] = None
    updated_at: datetime


# ============================================================================
# REPORTS SCHEMAS
# ============================================================================

class AdminDashboardResponse(BaseModel):
    """
    Admin dashboard summary statistics.
    """
    total_guest_houses: int
    total_rooms: int
    total_managers: int
    pending_approvals: int
    monthly_bookings: int
    overall_occupancy_rate: float


class ManagerDashboardResponse(BaseModel):
    """
    Manager dashboard summary for a guest house.
    """
    gh_id: UUID
    gh_name: str
    occupancy_rate: float
    active_bookings: int
    open_tickets: int
    upcoming_checkins: int


class OccupancyReportResponse(BaseModel):
    """
    Daily occupancy report for a guest house.
    """
    date: str  # ISO date
    occupancy_pct: float
    rooms_booked: int
    rooms_available: int


class OccupancyListResponse(BaseModel):
    """Occupancy report data for a date range."""
    gh_id: UUID
    data: List[OccupancyReportResponse]


# ============================================================================
# ERROR RESPONSE SCHEMAS
# ============================================================================

class ErrorResponse(BaseModel):
    """
    Standard error response format.
    
    Attributes:
        success: Always False for error responses
        error: Error details
            - code: Error code (VALIDATION_ERROR, UNAUTHORIZED, etc.)
            - message: Human-readable error message
            - details: Optional additional context
    """
    success: bool = False
    error: dict
