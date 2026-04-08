"""
SQLAlchemy ORM models for all entities.

This module defines the database schema for:
- Users (admin and manager accounts)
- Guest Houses
- Rooms and Room Sections
- Bookings and Guests
- Maintenance Tickets
- Settings

All models use UUID primary keys for better security and scalability.
Timestamps use UTC and are automatically managed.

Architecture Notes:
- Guest Houses have one primary manager (manager_id FK)
- Managers can be assigned multiple guest houses (handled via computed property)
- Rooms belong to guest houses and have multiple sections
- Bookings contain multiple guests and track room allocations
- Sections track occupancy status independently
"""

from datetime import datetime
from enum import Enum
from uuid import uuid4
from sqlalchemy import (
    Column, String, Integer, DateTime, Boolean, ForeignKey,
    Enum as SQLEnum, Text, Float, Time, UniqueConstraint, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


# ============================================================================
# ENUMS - Define all enumerated types used across the system
# ============================================================================

class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    MANAGER = "manager"


class BookingStatus(str, Enum):
    """Booking lifecycle status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class RoomSectionStatus(str, Enum):
    """Room section occupancy status enumeration."""
    AVAILABLE = "available"
    BOOKED = "booked"
    OCCUPIED = "occupied"
    PENDING_APPROVAL = "pending_approval"
    MAINTENANCE = "maintenance"


class MaintenanceStatus(str, Enum):
    """Maintenance ticket status enumeration."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"


class MaintenanceCategory(str, Enum):
    """Maintenance issue category enumeration."""
    ELECTRICAL = "Electrical"
    PLUMBING = "Plumbing"
    AC_HVAC = "AC/HVAC"
    FURNITURE = "Furniture"
    POST_CHECKOUT_CLEANING = "Post-checkout Cleaning"
    PEST_CONTROL = "Pest Control"
    APPLIANCES = "Appliances"
    OTHER = "Other"


class MaintenancePriority(str, Enum):
    """Maintenance priority level enumeration."""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class GuestType(str, Enum):
    """Booking guest type enumeration."""
    EMPLOYEE = "employee"
    VISITOR = "visitor"


class BedType(str, Enum):
    """Bed configuration enumeration."""
    SINGLE = "single"
    DOUBLE = "double"
    TWIN = "twin"


class OccupancyType(str, Enum):
    """Booking occupancy classification enumeration."""
    CORPORATE = "corporate"
    PERSONAL = "personal"
    OTHER = "other"


# ============================================================================
# USER MODEL - Admin and Manager accounts
# ============================================================================

class User(Base):
    """
    User account model for admin and manager roles.
    
    Attributes:
        id: UUID primary key
        name: Full name
        emp_id: Employee ID (unique, e.g., "EMP042")
        email: Login email (unique)
        phone: 10-digit phone number
        password_hash: Bcrypt hashed password (never store plaintext)
        role: "admin" or "manager"
        status: "active" or "inactive" (for soft delete)
        created_at: Account creation timestamp
        updated_at: Last update timestamp
        
    Relationships:
        guest_houses: Guest houses where this user is the primary manager
        
    Security Notes:
        - Passwords are bcrypt hashed with 12 rounds
        - Never return password_hash in API responses
        - Default status is "active"
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False, index=True)
    emp_id = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.MANAGER)
    status = Column(String(20), nullable=False, default="active")  # active, inactive
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    guest_houses = relationship("GuestHouse", back_populates="manager")
    
    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


# ============================================================================
# GUEST HOUSE MODEL - Properties managed by the system
# ============================================================================

class GuestHouse(Base):
    """
    Guest house property model.
    
    Attributes:
        id: UUID primary key
        name: Property name (e.g., "Mumbai Guest House")
        city: City location
        address: Full street address
        floors: Number of floors (used for room layout builder)
        manager_id: FK to primary manager user
        status: "active" or "inactive"
        created_at: Property creation timestamp
        updated_at: Last update timestamp
        
    Relationships:
        manager: Primary manager user (User.guest_houses)
        rooms: All rooms in this property (Room.guest_house)
        bookings: All bookings for this property
        maintenance_tickets: All maintenance tickets
        
    Notes:
        - Only one primary manager per guest house (1:N)
        - Frontend expects Manager.assignedGHs array (computed on API side)
        - Soft delete: set status="inactive" rather than removing
    """
    __tablename__ = "guest_houses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False, index=True)
    city = Column(String(100), nullable=False, index=True)
    address = Column(Text, nullable=False)
    floors = Column(Integer, nullable=False, default=1)
    manager_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(String(20), nullable=False, default="active")  # active, inactive
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    manager = relationship("User", back_populates="guest_houses")
    rooms = relationship("Room", back_populates="guest_house", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="guest_house")
    maintenance_tickets = relationship("MaintenanceTicket", back_populates="guest_house")
    
    def __repr__(self):
        return f"<GuestHouse {self.name} ({self.city})>"


# ============================================================================
# ROOM AND ROOM SECTION MODELS - Physical spaces
# ============================================================================

class Room(Base):
    """
    Room model representing a physical room in a guest house.
    
    Attributes:
        id: UUID primary key
        gh_id: FK to guest house
        number: Room number (e.g., "101", "G01")
        floor: Floor number
        grid_x, grid_y: Coordinates for visual layout canvas
        bhk_count: 1=single, 2=double, 3=triple (determines number of sections)
        amenities: JSON array of amenities (WiFi, AC, TV, Kitchenette, etc.)
        created_at: Room creation timestamp
        
    Relationships:
        guest_house: Parent guest house
        sections: Room sections (typically 1-3 depending on bhk_count)
        maintenance_tickets: Issues reported for this room
        
    Notes:
        - Rooms are divided into sections for flexible allocation
        - bhk_count = number of sections typically created
        - Amenities stored as JSON for flexibility
    """
    __tablename__ = "rooms"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    gh_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id"), nullable=False, index=True)
    number = Column(String(20), nullable=False)
    floor = Column(Integer, nullable=False)
    grid_x = Column(Integer, nullable=False, default=0)  # X position on layout canvas
    grid_y = Column(Integer, nullable=False, default=0)  # Y position on layout canvas
    bhk_count = Column(Integer, nullable=False, default=1)  # 1, 2, or 3
    amenities = Column(Text, nullable=True)  # JSON array or comma-separated string
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="rooms")
    sections = relationship("RoomSection", back_populates="room", cascade="all, delete-orphan")
    maintenance_tickets = relationship("MaintenanceTicket", back_populates="room")
    
    # Unique constraint: room number per guest house
    __table_args__ = (
        UniqueConstraint("gh_id", "number", name="uq_room_number_per_gh"),
    )
    
    def __repr__(self):
        return f"<Room {self.number}>"


class RoomSection(Base):
    """
    Room section model for flexible room allocation.
    
    A room can be divided into sections for portfolio bookings.
    Each section can be allocated independently.
    
    Attributes:
        id: UUID primary key
        room_id: FK to room
        section_id: String identifier ("A", "B", "C", etc.)
        label: Display name (e.g., "Section A", "Bed 1")
        bed_type: "single", "double", or "twin"
        status: Current occupancy status
        guest_name: Name if currently allocated
        booking_ref: Booking reference if allocated
        created_at: Creation timestamp
        
    Relationships:
        room: Parent room
        bookings: Bookings that reference this section
        
    Notes:
        - section_id is a string label ("A", "B", "C")
        - Booking.allocated_section stores the section_id string
        - Status drives availability for new bookings
        - Cannot delete if status != available
    """
    __tablename__ = "room_sections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    room_id = Column(UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=False, index=True)
    section_id = Column(String(20), nullable=False)  # "A", "B", "C"
    label = Column(String(100), nullable=False)  # Display name
    bed_type = Column(SQLEnum(BedType), nullable=False, default=BedType.DOUBLE)
    status = Column(SQLEnum(RoomSectionStatus), nullable=False, default=RoomSectionStatus.AVAILABLE)
    guest_name = Column(String(255), nullable=True)
    booking_ref = Column(String(50), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    room = relationship("Room", back_populates="sections")
    
    # Unique constraint: section_id per room
    __table_args__ = (
        UniqueConstraint("room_id", "section_id", name="uq_section_per_room"),
    )
    
    def __repr__(self):
        return f"<RoomSection {self.section_id}>"


# ============================================================================
# BOOKING MODELS - Guest bookings and allocations
# ============================================================================

class Booking(Base):
    """
    Booking model representing a guest house reservation.
    
    Attributes:
        id: UUID primary key
        ref: Unique booking reference (e.g., "GH-2026-ABC12345")
        gh_id: FK to guest house
        checkin: Check-in datetime
        checkout: Check-out datetime
        nights: Number of nights (computed from checkin/checkout)
        status: Current booking status
        actual_checkin: Actual check-in timestamp (set on checked_in status)
        actual_checkout: Actual check-out timestamp (set on completed status)
        pending_expires_at: Timestamp for auto-rejection (if status=pending)
        rejection_reason: Reason if rejected
        purpose: Trip purpose (e.g., "Project Work", "Family Visit")
        occupancy_type: "corporate", "personal", or "other"
        pickup: Whether pickup logistics are required
        drop: Whether drop logistics are required
        email_sent: Whether confirmation email was sent
        created_at: Booking creation timestamp
        updated_at: Last update timestamp
        
    Relationships:
        guest_house: Parent guest house
        guests: Array of booking guests
        
    Notes:
        - ref must be unique and follow pattern: GH-YEAR-UUID8CHARS
        - pending_expires_at is set on creation using booking_expiry_hours setting
        - Status transitions follow defined state machine (see models)
        - Sections are allocated via BookingGuest.allocated_section
    """
    __tablename__ = "bookings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    ref = Column(String(50), unique=True, nullable=False, index=True)
    gh_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id"), nullable=False, index=True)
    checkin = Column(DateTime, nullable=False, index=True)
    checkout = Column(DateTime, nullable=False)
    nights = Column(Integer, nullable=False)
    status = Column(SQLEnum(BookingStatus), nullable=False, default=BookingStatus.PENDING, index=True)
    actual_checkin = Column(DateTime, nullable=True)
    actual_checkout = Column(DateTime, nullable=True)
    pending_expires_at = Column(DateTime, nullable=True)
    rejection_reason = Column(Text, nullable=True)
    purpose = Column(String(255), nullable=False)
    occupancy_type = Column(SQLEnum(OccupancyType), nullable=False)
    pickup = Column(Boolean, nullable=False, default=False)
    drop = Column(Boolean, nullable=False, default=False)
    email_sent = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="bookings")
    guests = relationship("BookingGuest", back_populates="booking", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Booking {self.ref}>"


class BookingGuest(Base):
    """
    Guest record for a booking.
    
    A booking can have multiple guests. Each guest can have separate
    room allocation and travel logistics.
    
    Attributes:
        id: UUID primary key
        booking_id: FK to booking
        name: Guest full name
        phone: Contact phone number
        email: Email address
        company: Guest company/organization
        type: "employee" or "visitor"
        emp_id: Employee ID (if type=employee)
        gender: Gender
        allocated_room: Room ID assigned to this guest
        allocated_section: Section ID within room ("A", "B", "C")
        pickup_location: Pickup location (if pickup required)
        pickup_date: Pickup date
        pickup_time: Pickup time
        drop_location: Drop location (if drop required)
        drop_date: Drop date
        drop_time: Drop time
        created_at: Record creation timestamp
        
    Relationships:
        booking: Parent booking
        
    Notes:
        - Multiple guests can be in same room
        - Each guest can be allocated to different section
        - Pickup/drop can be per-guest (overrides booking-level setting)
    """
    __tablename__ = "booking_guests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    type = Column(SQLEnum(GuestType), nullable=False)
    emp_id = Column(String(50), nullable=True)
    gender = Column(String(20), nullable=False)  # male, female, other
    allocated_room = Column(UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=True)
    allocated_section = Column(String(20), nullable=True)  # "A", "B", "C"
    pickup_location = Column(String(255), nullable=True)
    pickup_date = Column(String(10), nullable=True)  # ISO date
    pickup_time = Column(String(5), nullable=True)  # HH:MM
    drop_location = Column(String(255), nullable=True)
    drop_date = Column(String(10), nullable=True)  # ISO date
    drop_time = Column(String(5), nullable=True)  # HH:MM
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    booking = relationship("Booking", back_populates="guests")
    
    def __repr__(self):
        return f"<BookingGuest {self.name}>"


# ============================================================================
# MAINTENANCE MODEL - Facility issue tracking
# ============================================================================

class MaintenanceTicket(Base):
    """
    Maintenance ticket model for facility issue tracking.
    
    Attributes:
        id: UUID primary key
        gh_id: FK to guest house
        room_id: FK to room where issue occurred
        section_id: Section ID where issue occurred
        floor: Floor number (denormalized for quick filtering)
        category: Issue category (Electrical, Plumbing, etc.)
        priority: Urgency level (Low, Medium, High)
        description: Detailed issue description
        status: Ticket lifecycle status
        reported_at: Timestamp when issue was reported
        resolved_at: Timestamp when issue was resolved
        resolution_hours: Hours taken to resolve (calculated)
        resolution_note: Resolution details
        created_at: Record creation timestamp
        
    Relationships:
        guest_house: Parent guest house
        room: Associated room
        
    Notes:
        - Creates auto-cleaning ticket on booking completion
        - Sections with open maintenance are blocked for new bookings
        - Resolution tracking for SLA management
    """
    __tablename__ = "maintenance_tickets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    gh_id = Column(UUID(as_uuid=True), ForeignKey("guest_houses.id"), nullable=False, index=True)
    room_id = Column(UUID(as_uuid=True), ForeignKey("rooms.id"), nullable=False, index=True)
    section_id = Column(String(20), nullable=False)  # "A", "B", "C"
    floor = Column(Integer, nullable=False)
    category = Column(SQLEnum(MaintenanceCategory), nullable=False)
    priority = Column(SQLEnum(MaintenancePriority), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(SQLEnum(MaintenanceStatus), nullable=False, default=MaintenanceStatus.OPEN, index=True)
    reported_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    resolution_hours = Column(Float, nullable=True)
    resolution_note = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    guest_house = relationship("GuestHouse", back_populates="maintenance_tickets")
    room = relationship("Room", back_populates="maintenance_tickets")
    
    def __repr__(self):
        return f"<MaintenanceTicket {self.id}>"


# ============================================================================
# SETTINGS MODEL - System-wide configuration
# ============================================================================

class Settings(Base):
    """
    System settings model (singleton table).
    
    Attributes:
        id: UUID primary key (always single record)
        company_name: Company display name
        checkin_time: Default check-in time (HH:MM)
        checkout_time: Default check-out time (HH:MM)
        cleaning_buffer_mins: Minutes before next booking allowed
        booking_expiry_hours: Hours before pending booking auto-reject
        smtp_host: SMTP server hostname
        smtp_port: SMTP server port
        smtp_user: SMTP authentication username
        smtp_pass_encrypted: SMTP password (encrypted at rest with Fernet)
        smtp_from_email: Sender email address
        dos_and_donts: Guest house rules (HTML/text)
        updated_at: Last update timestamp
        
    Notes:
        - Only one record should exist (singleton pattern)
        - SMTP password must be encrypted before storage
        - Use Fernet symmetric encryption from cryptography library
        - API endpoint: GET /api/settings/, PUT /api/settings/
    """
    __tablename__ = "settings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    company_name = Column(String(255), nullable=False, default="Bharat Infra Corp")
    checkin_time = Column(Time, nullable=False)  # e.g., 14:00
    checkout_time = Column(Time, nullable=False)  # e.g., 11:00
    cleaning_buffer_mins = Column(Integer, nullable=False, default=30)
    booking_expiry_hours = Column(Integer, nullable=False, default=24)
    smtp_host = Column(String(255), nullable=True)
    smtp_port = Column(Integer, nullable=True, default=587)
    smtp_user = Column(String(255), nullable=True)
    smtp_pass_encrypted = Column(String(500), nullable=True)  # Must be encrypted
    smtp_from_email = Column(String(255), nullable=True, default="noreply@bharatinfra.com")
    dos_and_donts = Column(Text, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Settings {self.company_name}>"
