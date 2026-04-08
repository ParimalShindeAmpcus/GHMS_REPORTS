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

from datetime import datetime, time as datetime_time
from typing import Optional, List
from enum import Enum
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator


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
        role: ADMIN or MANAGER
    """
    name: str = Field(..., min_length=1, max_length=120)
    emp_id: str = Field(..., min_length=1, max_length=30)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=20)
    password: str = Field(..., min_length=8)
    role: str = Field(..., pattern="^(ADMIN|MANAGER)$")


class UserUpdateRequest(BaseModel):
    """
    Update manager user request.
    
    All fields optional for partial updates.
    If password is provided, it will be bcrypt hashed.
    """
    name: Optional[str] = None
    phone: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8)
    status: Optional[str] = Field(None, pattern="^(ACTIVE|INACTIVE)$")


class UserResponse(BaseModel):
    """
    Manager user response.
    
    Never includes password_hash.
    Includes list of assigned guest houses.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    name: str
    emp_id: str
    email: EmailStr
    phone: str
    role: str
    status: str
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
        code: Property code (unique identifier)
        city_id: FK to city
        address: Full address
        floors: Number of floors
    """
    name: str = Field(..., min_length=1, max_length=150)
    code: str = Field(..., min_length=1, max_length=20)
    city_id: int
    address: str = Field(..., min_length=1)
    floors: int = Field(..., ge=1, le=10)


class GuestHouseUpdateRequest(BaseModel):
    """Update guest house request (partial)."""
    name: Optional[str] = None
    code: Optional[str] = None
    city_id: Optional[int] = None
    address: Optional[str] = None
    floors: Optional[int] = None
    status: Optional[str] = Field(None, pattern="^(ACTIVE|INACTIVE)$")


class GuestHouseResponse(BaseModel):
    """
    Guest house response.
    
    Includes code and city_id.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    name: str
    code: str
    city_id: int
    address: str
    floors: int
    status: str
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
        guest_house_id: Guest house to add room to
        room_number: Room number (e.g., "101", "G01")
        floor: Floor number
        grid_x, grid_y: Layout canvas coordinates
        bhk_count: 1 to 5 (bed count)
        room_type: Room type (1BHK, 2BHK, etc.)
        gender_type: Gender restriction (MALE, FEMALE, ANY)
        capacity: Guest capacity
        bed_number: Number of beds
        amenities: List of amenities (e.g., ["WiFi", "AC", "TV"])
    """
    guest_house_id: UUID
    room_number: str = Field(..., min_length=1, max_length=20)
    floor: int = Field(..., ge=1)
    grid_x: int = Field(default=0, ge=0)
    grid_y: int = Field(default=0, ge=0)
    bhk_count: int = Field(default=1, ge=1, le=5)
    room_type: str = Field(default="1BHK", pattern="^[1-5]BHK$")
    gender_type: str = Field(default="ANY", pattern="^(MALE|FEMALE|ANY)$")
    capacity: int = Field(default=1, ge=1)
    bed_number: int = Field(default=1, ge=1)
    amenities: Optional[List[str]] = None


class RoomUpdateRequest(BaseModel):
    """Update room request (partial)."""
    room_number: Optional[str] = None
    floor: Optional[int] = None
    grid_x: Optional[int] = None
    grid_y: Optional[int] = None
    bhk_count: Optional[int] = None
    room_type: Optional[str] = None
    gender_type: Optional[str] = None
    capacity: Optional[int] = None
    bed_number: Optional[int] = None
    is_active: Optional[bool] = None
    amenities: Optional[List[str]] = None


class RoomResponse(BaseModel):
    """
    Room response with sections.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    guest_house_id: UUID
    room_number: str
    floor: int
    grid_x: int
    grid_y: int
    bhk_count: int
    room_type: str
    gender_type: str
    capacity: int
    bed_number: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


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
        section_key: Section label ("A", "B", "C")
        label: Display name
        bed_type: SINGLE or DOUBLE
    """
    room_id: UUID
    section_key: str = Field(..., min_length=1, max_length=10)
    label: str = Field(..., min_length=1, max_length=50)
    bed_type: str = Field(..., pattern="^(SINGLE|DOUBLE)$")


class RoomSectionUpdateRequest(BaseModel):
    """Update room section request (partial)."""
    label: Optional[str] = None
    bed_type: Optional[str] = Field(None, pattern="^(SINGLE|DOUBLE)$")
    status: Optional[str] = Field(None, pattern="^(AVAILABLE|BOOKED|BLOCKED|CANCELLED)$")


class RoomSectionResponse(BaseModel):
    """
    Room section response.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    room_id: UUID
    section_key: str
    label: str
    bed_type: str
    status: str
    updated_at: datetime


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
        type: EMPLOYEE or VISITOR
        emp_id: Employee ID (if employee)
        gender: Gender (MALE, FEMALE, OTHER)
        room_section_id: Room section to allocate
        pickup_location: Pickup location/details (optional)
        drop_location: Drop location/details (optional)
    """
    name: str = Field(..., max_length=150)
    phone: str = Field(..., max_length=20)
    email: EmailStr
    company: str = Field(..., max_length=150)
    type: str = Field(..., pattern="^(EMPLOYEE|VISITOR)$")
    emp_id: Optional[str] = None
    gender: str = Field(..., pattern="^(MALE|FEMALE|OTHER)$")
    room_section_id: UUID
    pickup_location: Optional[str] = None
    drop_location: Optional[str] = None


class BookingCreateRequest(BaseModel):
    """
    Create booking request.
    
    Attributes:
        guest_house_id: Target guest house
        checkin_at: Check-in datetime (ISO format)
        checkout_at: Check-out datetime (ISO format)
        nights: Number of nights
        purpose: Trip purpose
        occupancy_type: SINGLE_SECTION or ENTIRE_UNIT
        guests: Array of booking guests
        pickup, drop: Logistics flags
    """
    guest_house_id: UUID
    checkin_at: datetime
    checkout_at: datetime
    nights: int = Field(..., ge=1)
    purpose: str = Field(..., max_length=255)
    occupancy_type: str = Field(..., pattern="^(SINGLE_SECTION|ENTIRE_UNIT)$")
    guests: List[BookingGuestCreateRequest]
    pickup: bool = False
    drop: bool = False


class BookingStatusUpdateRequest(BaseModel):
    """
    Update booking status request.
    
    Attributes:
        status: Target status (must be valid state transition)
        rejection_reason: Required if transitioning to rejected
        actual_checkin_at: Required if transitioning to checked_in
        actual_checkout_at: Required if transitioning to completed
    """
    status: str = Field(..., pattern="^(PENDING|CONFIRMED|CHECKED_IN|COMPLETED|REJECTED|CANCELLED)$")
    rejection_reason: Optional[str] = None
    cancellation_reason: Optional[str] = None
    actual_checkin_at: Optional[datetime] = None
    actual_checkout_at: Optional[datetime] = None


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
    room_section_id: Optional[UUID] = None
    created_at: datetime


class BookingResponse(BaseModel):
    """
    Booking response with full details.
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    ref: str
    guest_house_id: UUID
    checkin_at: datetime
    checkout_at: datetime
    nights: int
    status: str
    actual_checkin_at: Optional[datetime] = None
    actual_checkout_at: Optional[datetime] = None
    pending_expires_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    cancellation_reason: Optional[str] = None
    purpose: str
    occupancy_type: str
    notes: Optional[str] = None
    pickup: bool
    drop: bool
    email_sent: bool
    email_sent_at: Optional[datetime] = None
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
        guest_house_id: Guest house
        room_id: Room with issue
        room_section_id: Section ID (optional)
        category: Issue category (ELECTRICAL, PLUMBING, AC_HVAC, etc.)
        priority: Urgency (LOW, MEDIUM, HIGH)
        description: Issue details
        block_bookings: Whether to block new bookings for this room
    """
    guest_house_id: UUID
    room_id: UUID
    room_section_id: Optional[UUID] = None
    category: str = Field(..., pattern="^(ELECTRICAL|PLUMBING|AC_HVAC|FURNITURE|POST_CHECKOUT_CLEANING|PEST_CONTROL|APPLIANCES|OTHER)$")
    priority: str = Field(..., pattern="^(LOW|MEDIUM|HIGH)$")
    description: str = Field(..., min_length=1)
    block_bookings: bool = True


class MaintenanceUpdateRequest(BaseModel):
    """Update maintenance ticket request (partial)."""
    status: Optional[str] = Field(None, pattern="^(OPEN|IN_PROGRESS|RESOLVED)$")
    priority: Optional[str] = Field(None, pattern="^(LOW|MEDIUM|HIGH)$")
    description: Optional[str] = None
    block_bookings: Optional[bool] = None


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
    guest_house_id: UUID
    room_id: UUID
    room_section_id: Optional[UUID] = None
    category: str
    priority: str
    description: str
    status: str
    block_bookings: bool
    reported_by: Optional[UUID] = None
    reported_at: datetime
    work_started_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution_hours: Optional[float] = None
    resolution_note: Optional[str] = None
    updated_at: datetime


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
    default_checkin_time: Optional[str] = None  # HH:MM
    default_checkout_time: Optional[str] = None  # HH:MM
    cleaning_buffer_minutes: Optional[int] = None
    booking_expiry_hours: Optional[int] = None
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_user: Optional[str] = None
    smtp_pass_encrypted: Optional[str] = None  # Will be encrypted on backend
    smtp_from_email: Optional[str] = None
    dos_and_donts: Optional[str] = None


class SettingsResponse(BaseModel):
    """
    System settings response.
    
    Never includes SMTP password in response!
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    company_name: str
    default_checkin_time: str  # HH:MM
    default_checkout_time: str  # HH:MM
    cleaning_buffer_minutes: int
    booking_expiry_hours: int
    smtp_from_email: str
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_user: Optional[str] = None
    dos_and_donts: Optional[str] = None
    updated_at: datetime
    
    @field_validator('default_checkin_time', mode='before')
    @classmethod
    def format_checkin_time(cls, v):
        if isinstance(v, datetime_time):
            return v.strftime('%H:%M')
        return v
    
    @field_validator('default_checkout_time', mode='before')
    @classmethod
    def format_checkout_time(cls, v):
        if isinstance(v, datetime_time):
            return v.strftime('%H:%M')
        return v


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
