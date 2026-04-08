"""
SQLAlchemy ORM models for all entities.

This module defines the database schema for:
- Users (admin and manager accounts)
- Guest Houses, Rooms, and Room Sections
- Bookings, Guests, and Transport
- Maintenance Tickets
- Expenses, Notifications, and Audit
- System Settings and Email Log

All models use UUID primary keys for security and scalability.
Timestamps use TIMESTAMPTZ and are automatically managed.

Key Architecture:
- Multiple managers can be assigned to a guest house via GuestHouseManager
- Rooms have multiple sections for flexible allocation
- Bookings track section allocations with date/time ranges
- Transport and expenses are tracked independently
- Audit log and notifications track all system events
"""

from datetime import datetime, date, time as datetime_time
from enum import Enum
from uuid import uuid4
from decimal import Decimal
from sqlalchemy import (
    Column, String, Integer, DateTime, Boolean, ForeignKey, Text, Float, Time,
    UniqueConstraint, CheckConstraint, Date, NUMERIC, SmallInteger, Interval,
    Enum as SQLEnum
)
from sqlalchemy.dialects.postgresql import UUID, INET, JSONB
from sqlalchemy.orm import relationship

from app.database import Base


# ============================================================================
# ENUMS - Define all enumerated types used across the system
# ============================================================================

class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"


class UserStatus(str, Enum):
    """User account status enumeration."""
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class Gender(str, Enum):
    """Gender enumeration."""
    MALE = "MALE"
    FEMALE = "FEMALE"
    OTHER = "OTHER"


class GuestType(str, Enum):
    """Guest type enumeration (employee vs external visitor)."""
    EMPLOYEE = "EMPLOYEE"
    VISITOR = "VISITOR"


class BedType(str, Enum):
    """Bed configuration enumeration."""
    SINGLE = "SINGLE"
    DOUBLE = "DOUBLE"


class RoomType(str, Enum):
    """Room configuration by bhk/size."""
    BHK_1 = "1BHK"
    BHK_2 = "2BHK"
    BHK_3 = "3BHK"
    BHK_4 = "4BHK"
    BHK_5 = "5BHK"


class RoomGenderType(str, Enum):
    """Room gender restriction."""
    MALE = "MALE"
    FEMALE = "FEMALE"
    ANY = "ANY"


class RoomStatus(str, Enum):
    """Room occupancy status enumeration."""
    AVAILABLE = "AVAILABLE"
    BOOKED = "BOOKED"
    OCCUPIED = "OCCUPIED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    MAINTENANCE = "MAINTENANCE"


class BookingStatus(str, Enum):
    """Booking lifecycle status enumeration."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CHECKED_IN = "CHECKED_IN"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


class OccupancyType(str, Enum):
    """Booking occupancy classification."""
    SINGLE_SECTION = "SINGLE_SECTION"
    ENTIRE_UNIT = "ENTIRE_UNIT"


class MaintenanceCategory(str, Enum):
    """Maintenance issue category enumeration."""
    ELECTRICAL = "ELECTRICAL"
    PLUMBING = "PLUMBING"
    AC_HVAC = "AC_HVAC"
    FURNITURE = "FURNITURE"
    POST_CHECKOUT_CLEANING = "POST_CHECKOUT_CLEANING"
    PEST_CONTROL = "PEST_CONTROL"
    APPLIANCES = "APPLIANCES"
    OTHER = "OTHER"


class MaintenanceStatus(str, Enum):
    """Maintenance ticket status enumeration."""
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"


class MaintenancePriority(str, Enum):
    """Maintenance priority level enumeration."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class TransportType(str, Enum):
    """Transport trip type."""
    PICKUP = "PICKUP"
    DROP = "DROP"


class VehicleType(str, Enum):
    """Vehicle type enumeration."""
    CAR = "CAR"
    VAN = "VAN"
    BUS = "BUS"
    AUTO_ARRANGE = "AUTO_ARRANGE"


class TransportStatus(str, Enum):
    """Transport request status."""
    REQUESTED = "REQUESTED"
    CONFIRMED = "CONFIRMED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class NotificationEvent(str, Enum):
    """Notification event types."""
    BOOKING_SUBMITTED = "BOOKING_SUBMITTED"
    BOOKING_APPROVED = "BOOKING_APPROVED"
    BOOKING_REJECTED = "BOOKING_REJECTED"
    BOOKING_CANCELLED = "BOOKING_CANCELLED"
    CHECKIN = "CHECKIN"
    CHECKOUT = "CHECKOUT"
    BOOKING_EXPIRED = "BOOKING_EXPIRED"
    MAINTENANCE_CREATED = "MAINTENANCE_CREATED"
    MAINTENANCE_STARTED = "MAINTENANCE_STARTED"
    MAINTENANCE_RESOLVED = "MAINTENANCE_RESOLVED"


class NotificationRoleTarget(str, Enum):
    """Notification target role."""
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    GUEST = "GUEST"


class AuditAction(str, Enum):
    """Audit log action types."""
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    CHECKIN = "CHECKIN"
    CHECKOUT = "CHECKOUT"
    CANCEL = "CANCEL"


class ExpenseCategory(str, Enum):
    """Expense category enumeration."""
    CLEANING = "CLEANING"
    FOOD = "FOOD"
    REPAIRS = "REPAIRS"
    MAINTENANCE = "MAINTENANCE"
    MISC = "MISC"


class SectionStatus(str, Enum):
    """Section booking allocation status."""
    BOOKED = "BOOKED"
    BLOCKED = "BLOCKED"
    AVAILABLE = "AVAILABLE"
    CANCELLED = "CANCELLED"



# ============================================================================
# CITY MODEL - Geo-location reference
# ============================================================================

class City(Base):
    """City/state reference for guest house locations."""
    __tablename__ = "cities"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    state = Column(String(100))
    country = Column(String(100), nullable=False, default="India")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("name", "state", name="uq_city_state"),
    )
    
    def __repr__(self):
        return f"<City {self.name}>"


# ============================================================================
# USER MODEL - Admin and Manager accounts
# ============================================================================

class User(Base):
    """
    User account model for admin and manager roles.
    
    Attributes:
        id: UUID primary key
        name: Full name
        emp_id: Employee ID (unique)
        email: Login email (unique)
        phone: Contact phone
        password_hash: Bcrypt hashed password
        role: ADMIN or MANAGER
        status: ACTIVE or INACTIVE
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(120), nullable=False)
    emp_id = Column(String(30), unique=True)
    email = Column(String(150), nullable=False, unique=True)
    phone = Column(String(20))
    role = Column(SQLEnum(UserRole), nullable=False)
    status = Column(SQLEnum(UserStatus), nullable=False, default=UserStatus.ACTIVE)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    password_resets = relationship("PasswordReset", back_populates="user", cascade="all, delete-orphan")
    guest_house_managers = relationship("GuestHouseManager", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.email} ({self.role.value})>"


# ============================================================================
# PASSWORD RESET MODEL
# ============================================================================

class PasswordReset(Base):
    """Password reset token management."""
    __tablename__ = "password_resets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    reset_token = Column(String(255), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="password_resets")
    
    def __repr__(self):
        return f"<PasswordReset {self.user_id}>"


# ============================================================================
# GUEST HOUSE MODEL - Properties managed by the system
# ============================================================================

class GuestHouse(Base):
    """
    Guest house property model.
    
    Attributes:
        id: UUID primary key
        name: Property name (unique)
        code: Property code (unique)
        city_id: FK to city
        address: Full street address
        floors: Number of floors
        status: ACTIVE or INACTIVE
        created_at: Property creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "guest_houses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(150), nullable=False, unique=True)
    code = Column(String(20), nullable=False, unique=True)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=False)
    address = Column(Text, nullable=False)
    floors = Column(SmallInteger, default=1)
    status = Column(SQLEnum(UserStatus), nullable=False, default=UserStatus.ACTIVE)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    managers = relationship("GuestHouseManager", back_populates="guest_house", cascade="all, delete-orphan")
    rooms = relationship("Room", back_populates="guest_house", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="guest_house", cascade="all, delete-orphan")
    maintenance_tickets = relationship("MaintenanceTicket", back_populates="guest_house", cascade="all, delete-orphan")
    expenses = relationship("Expense", back_populates="guest_house", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<GuestHouse {self.name} ({self.code})>"


# ============================================================================
# GUEST HOUSE MANAGER MODEL - Multiple manager support
# ============================================================================

class GuestHouseManager(Base):
    """
    Guest house manager assignment.
    Multiple managers can manage the same guest house.
    """
    __tablename__ = "guest_house_managers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    guest_house_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assigned_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    unassigned_at = Column(DateTime)
    is_active = Column(Boolean, nullable=False, default=True)
    
    __table_args__ = (
        UniqueConstraint("guest_house_id", "user_id", name="uq_gh_manager"),
    )
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="managers")
    user = relationship("User", back_populates="guest_house_managers")
    
    def __repr__(self):
        return f"<GuestHouseManager {self.user_id} -> {self.guest_house_id}>"


# ============================================================================
# AMENITY MODEL - Lookup table
# ============================================================================

class Amenity(Base):
    """Amenity lookup table."""
    __tablename__ = "amenities"
    
    id = Column(SmallInteger, primary_key=True)
    name = Column(String(60), nullable=False, unique=True)
    
    # Relationships
    room_amenities = relationship("RoomAmenity", back_populates="amenity", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Amenity {self.name}>"


# ============================================================================
# ROOM AND ROOM AMENITY MODELS - Physical spaces
# ============================================================================

class Room(Base):
    """
    Room model representing a physical room in a guest house.
    
    Attributes:
        id: UUID primary key
        guest_house_id: FK to guest house
        room_number: Room number (unique per guest house)
        floor: Floor number
        grid_x, grid_y: Layout coordinates
        bhk_count: Size indicator
        room_type: Room type enum (1BHK, 2BHK, etc.)
        gender_type: Gender restriction
        capacity: Guest capacity
        bed_number: Number of beds
        is_active: Active status
    """
    __tablename__ = "rooms"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    guest_house_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id", ondelete="CASCADE"), nullable=False)
    room_number = Column(String(20), nullable=False)
    floor = Column(SmallInteger, default=0)
    grid_x = Column(SmallInteger, default=0)
    grid_y = Column(SmallInteger, default=0)
    bhk_count = Column(SmallInteger, default=1)
    room_type = Column(SQLEnum(RoomType), default=RoomType.BHK_1)
    gender_type = Column(SQLEnum(RoomGenderType), default=RoomGenderType.ANY)
    capacity = Column(SmallInteger, default=1)
    bed_number = Column(SmallInteger, default=1)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("guest_house_id", "room_number", name="uq_room_number_per_gh"),
        UniqueConstraint("guest_house_id", "floor", "grid_x", "grid_y", name="uq_room_grid"),
    )
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="rooms")
    sections = relationship("RoomSection", back_populates="room", cascade="all, delete-orphan")
    room_amenities = relationship("RoomAmenity", back_populates="room", cascade="all, delete-orphan")
    maintenance_tickets = relationship("MaintenanceTicket", back_populates="room")
    
    def __repr__(self):
        return f"<Room {self.room_number}>"


class RoomAmenity(Base):
    """Junction table for room-amenity relationship."""
    __tablename__ = "room_amenities"
    
    room_id = Column(UUID(as_uuid=True), ForeignKey("rooms.id", ondelete="CASCADE"), primary_key=True)
    amenity_id = Column(SmallInteger, ForeignKey("amenities.id", ondelete="CASCADE"), primary_key=True)
    
    # Relationships
    room = relationship("Room", back_populates="room_amenities")
    amenity = relationship("Amenity", back_populates="room_amenities")


# ============================================================================
# ROOM SECTION MODEL - Flexible room allocation
# ============================================================================

class RoomSection(Base):
    """
    Room section for flexible allocation within a room.
    
    Attributes:
        id: UUID primary key
        room_id: FK to room
        section_key: Section identifier (e.g., "A", "B")
        label: Display label
        bed_type: Bed type (SINGLE, DOUBLE)
        status: Current status
        updated_at: Last update
    """
    __tablename__ = "room_sections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    room_id = Column(UUID(as_uuid=True), ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    section_key = Column(String(10), nullable=False)
    label = Column(String(50), nullable=False)
    bed_type = Column(SQLEnum(BedType), nullable=False, default=BedType.SINGLE)
    status = Column(SQLEnum(RoomStatus), nullable=False, default=RoomStatus.AVAILABLE)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("room_id", "section_key", name="uq_section_per_room"),
    )
    
    # Relationships
    room = relationship("Room", back_populates="sections")
    booking_section_allocations = relationship("BookingSectionAllocation", back_populates="room_section")
    booking_guests = relationship("BookingGuest", back_populates="room_section")
    
    def __repr__(self):
        return f"<RoomSection {self.section_key}>"


# ============================================================================
# GUEST MODEL - Guest profiles
# ============================================================================

class Guest(Base):
    """
    Guest profile stored independently of bookings.
    
    Attributes:
        id: UUID primary key
        name: Full name
        email: Email address
        phone: Phone number
        gender: Gender
        guest_type: EMPLOYEE or VISITOR
        emp_id: Employee ID
        visitor_id: Visitor ID
        company: Company name
        department: Department
    """
    __tablename__ = "guests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(150), nullable=False)
    email = Column(String(150))
    phone = Column(String(20), nullable=False)
    gender = Column(SQLEnum(Gender), default=Gender.MALE)
    guest_type = Column(SQLEnum(GuestType), nullable=False, default=GuestType.VISITOR)
    emp_id = Column(String(50))
    visitor_id = Column(String(50))
    company = Column(String(150))
    department = Column(String(150))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    booking_guests = relationship("BookingGuest", back_populates="guest")
    transport_requests = relationship("TransportRequest", back_populates="guest")
    
    def __repr__(self):
        return f"<Guest {self.name}>"


# ============================================================================
# BOOKING MODEL - Guest reservations
# ============================================================================

class Booking(Base):
    """
    Booking model representing a guest house reservation.
    
    Attributes:
        id: UUID primary key
        ref: Unique booking reference
        guest_house_id: FK to guest house
        created_by: FK to user who created booking
        checkin_at: Check-in datetime
        checkout_at: Check-out datetime
        actual_checkin_at: Actual check-in time
        actual_checkout_at: Actual check-out time
        nights: Number of nights
        status: Booking status
        occupancy_type: SINGLE_SECTION or ENTIRE_UNIT
        purpose: Trip purpose
        notes: Additional notes
        cancellation_reason: If cancelled
        rejection_reason: If rejected
        pending_expires_at: Auto-rejection time for pending bookings
        email_sent: Whether confirmation email was sent
        email_sent_at: Timestamp of email sending
    """
    __tablename__ = "bookings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    ref = Column(String(20), nullable=False, unique=True)
    guest_house_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id"))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    checkin_at = Column(DateTime, nullable=False)
    checkout_at = Column(DateTime, nullable=False)
    actual_checkin_at = Column(DateTime)
    actual_checkout_at = Column(DateTime)
    nights = Column(SmallInteger)
    status = Column(SQLEnum(BookingStatus), nullable=False, default=BookingStatus.PENDING)
    occupancy_type = Column(SQLEnum(OccupancyType), nullable=False, default=OccupancyType.SINGLE_SECTION)
    purpose = Column(Text)
    notes = Column(Text)
    cancellation_reason = Column(Text)
    rejection_reason = Column(Text)
    pending_expires_at = Column(DateTime)
    email_sent = Column(Boolean, nullable=False, default=False)
    email_sent_at = Column(DateTime)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="bookings")
    booking_guests = relationship("BookingGuest", back_populates="booking", cascade="all, delete-orphan")
    booking_section_allocations = relationship("BookingSectionAllocation", back_populates="booking", cascade="all, delete-orphan")
    transport_requests = relationship("TransportRequest", back_populates="booking", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="booking")
    email_logs = relationship("EmailLog", back_populates="booking")
    
    def __repr__(self):
        return f"<Booking {self.ref}>"


# ============================================================================
# BOOKING GUEST MODEL - Guest records per booking
# ============================================================================

class BookingGuest(Base):
    """
    Individual guest in a booking.
    Each booking can have multiple guests.
    """
    __tablename__ = "booking_guests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    guest_id = Column(UUID(as_uuid=True), ForeignKey("guests.id", ondelete="RESTRICT"), nullable=False)
    room_section_id = Column(UUID(as_uuid=True), ForeignKey("room_sections.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("booking_id", "guest_id", name="uq_guest_per_booking"),
    )
    
    # Relationships
    booking = relationship("Booking", back_populates="booking_guests")
    guest = relationship("Guest", back_populates="booking_guests")
    room_section = relationship("RoomSection", back_populates="booking_guests")
    
    def __repr__(self):
        return f"<BookingGuest {self.guest_id} in {self.booking_id}>"


# ============================================================================
# BOOKING SECTION ALLOCATION MODEL - Time-based section occupancy
# ============================================================================

class BookingSectionAllocation(Base):
    """
    Time-based allocation of room sections to bookings.
    Prevents overlapping bookings with optional buffer time.
    """
    __tablename__ = "booking_section_allocations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    room_section_id = Column(UUID(as_uuid=True), ForeignKey("room_sections.id", ondelete="RESTRICT"), nullable=False)
    start_at = Column(DateTime, nullable=False)
    end_at = Column(DateTime, nullable=False)
    buffer_end_at = Column(DateTime)
    status = Column(SQLEnum(SectionStatus), nullable=False, default=SectionStatus.BOOKED)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        CheckConstraint("end_at > start_at", name="chk_alloc_end_after_start"),
        CheckConstraint("buffer_end_at IS NULL OR buffer_end_at >= end_at", name="chk_alloc_buffer"),
    )
    
    # Relationships
    booking = relationship("Booking", back_populates="booking_section_allocations")
    room_section = relationship("RoomSection", back_populates="booking_section_allocations")
    
    def __repr__(self):
        return f"<BookingSectionAllocation {self.id}>"


# ============================================================================
# TRANSPORT REQUEST MODEL - Pickup/drop logistics
# ============================================================================

class TransportRequest(Base):
    """
    Transport request for guest pickup/drop.
    
    Attributes:
        id: UUID primary key
        booking_id: FK to booking
        guest_id: FK to guest
        trip_type: PICKUP or DROP
        location: Transport location
        scheduled_date: Date of transport
        scheduled_at: Scheduled time
        vehicle_type: Vehicle type required
        notes: Additional notes
        status: Request status
    """
    __tablename__ = "transport_requests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    guest_id = Column(UUID(as_uuid=True), ForeignKey("guests.id", ondelete="CASCADE"), nullable=False)
    trip_type = Column(SQLEnum(TransportType), nullable=False)
    location = Column(String(255), nullable=False)
    scheduled_date = Column(Date, nullable=False)
    scheduled_at = Column(DateTime, nullable=False)
    vehicle_type = Column(SQLEnum(VehicleType), nullable=False, default=VehicleType.CAR)
    notes = Column(Text)
    status = Column(SQLEnum(TransportStatus), nullable=False, default=TransportStatus.REQUESTED)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("booking_id", "guest_id", "trip_type", name="uq_transport_per_guest_type"),
    )
    
    # Relationships
    booking = relationship("Booking", back_populates="transport_requests")
    guest = relationship("Guest", back_populates="transport_requests")
    
    def __repr__(self):
        return f"<TransportRequest {self.trip_type.value}>"


# ============================================================================
# MAINTENANCE TICKET MODEL - Facility issue tracking
# ============================================================================

class MaintenanceTicket(Base):
    """
    Maintenance ticket for facility issues.
    
    Attributes:
        id: UUID primary key
        guest_house_id: FK to guest house
        room_id: FK to room
        room_section_id: FK to room section (optional)
        category: Issue category
        priority: Priority level
        description: Issue description
        status: Ticket status
        block_bookings: Whether to block new bookings
        reported_by: FK to user who reported
        reported_at: When reported
        work_started_at: When work started
        resolved_at: When resolved
        resolution_note: Resolution details
        resolution_hours: Hours to resolve
    """
    __tablename__ = "maintenance_tickets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    guest_house_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id", ondelete="CASCADE"), nullable=False)
    room_id = Column(UUID(as_uuid=True), ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    room_section_id = Column(UUID(as_uuid=True), ForeignKey("room_sections.id", ondelete="SET NULL"))
    category = Column(SQLEnum(MaintenanceCategory), nullable=False)
    priority = Column(SQLEnum(MaintenancePriority), nullable=False, default=MaintenancePriority.MEDIUM)
    description = Column(Text, nullable=False)
    status = Column(SQLEnum(MaintenanceStatus), nullable=False, default=MaintenanceStatus.OPEN)
    block_bookings = Column(Boolean, nullable=False, default=True)
    reported_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    reported_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    work_started_at = Column(DateTime)
    resolved_at = Column(DateTime)
    resolution_note = Column(Text)
    resolution_hours = Column(NUMERIC(6, 2))
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        CheckConstraint("resolved_at IS NULL OR resolved_at >= reported_at", name="chk_resolved_after_reported"),
        CheckConstraint("status <> 'RESOLVED' OR resolution_note IS NOT NULL", name="chk_resolution_needs_note"),
    )
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="maintenance_tickets")
    room = relationship("Room", back_populates="maintenance_tickets")
    room_section = relationship("RoomSection")
    notifications = relationship("Notification", back_populates="maintenance_ticket")
    
    def __repr__(self):
        return f"<MaintenanceTicket {self.id}>"


# ============================================================================
# EXPENSE MODEL - Facility expenses
# ============================================================================

class Expense(Base):
    """
    Expense record for guest house.
    
    Attributes:
        id: UUID primary key
        guest_house_id: FK to guest house
        category: Expense category
        amount: Amount spent
        description: Description
        expense_date: Date of expense
        receipt_ref: Receipt reference
        created_by: FK to user who created
    """
    __tablename__ = "expenses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    guest_house_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id", ondelete="RESTRICT"), nullable=False)
    category = Column(SQLEnum(ExpenseCategory), nullable=False)
    amount = Column(NUMERIC(14, 2), nullable=False)
    description = Column(Text)
    expense_date = Column(Date, nullable=False)
    receipt_ref = Column(String(100))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="expenses")
    
    def __repr__(self):
        return f"<Expense {self.category.value}>"


# ============================================================================
# NOTIFICATION MODEL - System event notifications
# ============================================================================

class Notification(Base):
    """
    Notification for system events.
    
    Attributes:
        id: UUID primary key
        user_id: FK to user
        guest_id: FK to guest
        role_target: Target role
        event_type: Event type
        booking_id: FK to related booking
        room_id: FK to related room
        ticket_id: FK to related maintenance ticket
        payload: JSON payload
        is_read: Whether read
        is_sent: Whether sent
        sent_at: When sent
    """
    __tablename__ = "notifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    guest_id = Column(UUID(as_uuid=True), ForeignKey("guests.id", ondelete="SET NULL"))
    role_target = Column(SQLEnum(NotificationRoleTarget))
    event_type = Column(SQLEnum(NotificationEvent), nullable=False)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="SET NULL"))
    room_id = Column(UUID(as_uuid=True), ForeignKey("rooms.id", ondelete="SET NULL"))
    maintenance_ticket_id = Column(UUID(as_uuid=True), ForeignKey("maintenance_tickets.id", ondelete="SET NULL"))
    payload = Column(JSONB)
    is_read = Column(Boolean, nullable=False, default=False)
    is_sent = Column(Boolean, nullable=False, default=False)
    sent_at = Column(DateTime)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        CheckConstraint("user_id IS NOT NULL OR guest_id IS NOT NULL", name="chk_notif_target"),
    )
    
    # Relationships
    user = relationship("User")
    guest = relationship("Guest")
    booking = relationship("Booking", back_populates="notifications")
    room = relationship("Room")
    maintenance_ticket = relationship("MaintenanceTicket", back_populates="notifications")
    
    def __repr__(self):
        return f"<Notification {self.event_type.value}>"


# ============================================================================
# AUDIT LOG MODEL - Action audit trail
# ============================================================================

class AuditLog(Base):
    """
    Audit log for tracking all user actions.
    
    Attributes:
        id: BIGINT primary key
        performed_by: FK to user performing action
        action: Action type
        entity_type: Type of entity affected
        entity_id: ID of entity affected
        old_data: Previous values (JSONB)
        new_data: New values (JSONB)
        ip_address: IP address of request
        user_agent: User agent string
    """
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    action = Column(SQLEnum(AuditAction), nullable=False)
    entity_type = Column(String(60), nullable=False)
    entity_id = Column(UUID(as_uuid=True))
    old_data = Column(JSONB)
    new_data = Column(JSONB)
    ip_address = Column(INET)
    user_agent = Column(Text)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    
    def __repr__(self):
        return f"<AuditLog {self.action.value}>"


# ============================================================================
# EMAIL LOG MODEL - Email delivery tracking
# ============================================================================

class EmailLog(Base):
    """
    Email delivery log.
    
    Attributes:
        id: BIGINT primary key
        booking_id: FK to booking
        to_email: Recipient email
        subject: Email subject
        body: Email body
        status: Send status
        sent_at: When sent
        error_msg: Error message if failed
    """
    __tablename__ = "email_log"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id", ondelete="SET NULL"))
    to_email = Column(String(150), nullable=False)
    subject = Column(String(255), nullable=False)
    body = Column(Text)
    status = Column(String(20), nullable=False, default="PENDING")
    sent_at = Column(DateTime)
    error_msg = Column(Text)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    booking = relationship("Booking", back_populates="email_logs")
    
    def __repr__(self):
        return f"<EmailLog {self.to_email}>"


# ============================================================================
# SYSTEM SETTINGS MODEL - Singleton configuration table
# ============================================================================

class SystemSettings(Base):
    """
    System-wide settings (singleton table).
    Only one record should exist.
    
    Attributes:
        id: Default 1 (enforced by CHECK constraint)
        company_name: Company display name
        default_checkin_time: Default check-in time
        default_checkout_time: Default check-out time
        cleaning_buffer_minutes: Cleaning buffer in minutes
        booking_expiry_hours: Hours before pending booking expires
        smtp_from_email: Sender email address
        smtp_host: SMTP server hostname
        smtp_port: SMTP server port
        smtp_user: SMTP username
        smtp_pass_encrypted: Encrypted SMTP password
        dos_and_donts: Guest house rules/policies
    """
    __tablename__ = "system_settings"
    
    id = Column(SmallInteger, primary_key=True, default=1)
    company_name = Column(String(200), nullable=False, default="Bharat Infra Corp")
    default_checkin_time = Column(Time, nullable=False, default=datetime_time(14, 0))
    default_checkout_time = Column(Time, nullable=False, default=datetime_time(11, 0))
    cleaning_buffer_minutes = Column(SmallInteger, nullable=False, default=60)
    booking_expiry_hours = Column(SmallInteger, nullable=False, default=4)
    smtp_from_email = Column(String(150), nullable=False, default="noreply@bharatinfra.com")
    smtp_host = Column(String(255))
    smtp_port = Column(SmallInteger, nullable=False, default=587)
    smtp_user = Column(String(150))
    smtp_pass_encrypted = Column(Text)
    dos_and_donts = Column(Text)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (
        CheckConstraint("id = 1", name="ck_single_settings_row"),
    )
    
    def __repr__(self):
        return f"<SystemSettings {self.company_name}>"
