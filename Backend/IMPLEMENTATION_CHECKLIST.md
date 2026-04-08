# Backend Implementation Checklist & Developer Guide

**Status:** Skeleton implementation complete ✅  
**Next Phase:** Full endpoint implementation  
**Target:** All 36 endpoints production-ready

---

## 📋 Pre-Implementation Setup

### Database Setup
- [ ] Create PostgreSQL database (`createdb ghms_db`)
- [ ] Create database user with appropriate permissions
- [ ] Configure DATABASE_URL in `.env`
- [ ] Verify connection: `python -c "from app.database import engine; engine.connect()"`

### Environment Configuration
- [ ] Copy `.env.example` to `.env`
- [ ] Generate JWT_SECRET_KEY: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- [ ] Set DEBUG=False for production
- [ ] Configure CORS_ORIGINS for frontend domain
- [ ] Setup SMTP credentials if email notifications needed

### Initial Database Migration
- [ ] Create initial migration: `alembic revision --autogenerate -m "Initial schema"`
- [ ] Apply migrations: `alembic upgrade head`
- [ ] Verify tables created: `psql ghms_db -c "\dt"`

### Dependency Installation
- [ ] Install requirements: `pip install -r requirements.txt`
- [ ] Verify FastAPI: `python -c "import fastapi; print(fastapi.__version__)"`
- [ ] Test server startup: `python main.py` (should run without errors)

---

## 🔐 Authentication Implementation

### Priority: CRITICAL (Blocks all other features)

#### Endpoint: POST /api/v1/auth/login
- [ ] Query user by email (case-insensitive)
- [ ] Verify password against bcrypt hash
- [ ] Check user.status == "active"
- [ ] Generate JWT access token with exp claim
- [ ] Generate JWT refresh token
- [ ] Return TokenResponse with expires_in
- [ ] Unit tests for valid/invalid credentials
- [ ] Unit tests for inactive users
- [ ] **Security**: Rate limit login attempts (5 per minute)
- [ ] **Security**: Log failed login attempts

**Implementation Notes:**
```python
# Example flow
user = db.query(User).filter(User.email == request.email).first()
if not user:
    # Log failed attempt
    raise HTTPException(401, "Invalid credentials")
if not verify_password(request.password, user.password_hash):
    # Log failed attempt
    raise HTTPException(401, "Invalid credentials")
if user.status != "active":
    raise HTTPException(403, "User inactive")
# Generate tokens and return
```

#### Endpoint: POST /api/v1/auth/refresh
- [ ] Decode refresh token
- [ ] Verify token type == "refresh"
- [ ] Check token not in blacklist (if implementing stateful logout)
- [ ] Query user for current role
- [ ] Generate new access token
- [ ] Generate new refresh token (rotation)
- [ ] Optionally invalidate old refresh token
- [ ] Unit tests for valid/expired refresh tokens
- [ ] **Security**: Implement refresh token blacklist in Redis

#### Endpoint: GET /api/v1/auth/me
- [ ] Already implemented ✅
- [ ] Add test case in test_auth.py
- [ ] Verify token extraction from header
- [ ] Verify user record still exists

#### Endpoint: POST /api/v1/auth/logout
- [ ] Add token to blacklist (if stateful)
- [ ] Audit log the logout
- [ ] Return success message
- [ ] **Note**: Optional -- frontend can implement client-side logout

---

## 👥 Users (Managers) Implementation

### Priority: HIGH

#### Endpoint: POST /api/v1/users/ (Create Manager)
- [ ] Validate all required fields
- [ ] Check email uniqueness (case-insensitive)
- [ ] Check emp_id uniqueness
- [ ] Verify manager role assignment is valid
- [ ] **Security**: Hash password with bcrypt (12 rounds)
- [ ] **Security**: Never return password_hash in response
- [ ] Create User record
- [ ] Return UserResponse without password
- [ ] Unit tests for duplicate email/emp_id
- [ ] Integration test: Create and login as new manager
- [ ] **Note**: Password should be temporary; user must change on first login

**Bug Fix (C2):** Current code stores plaintext passwords. Fix:
```python
user = User(
    ...
    password_hash=hash_password(request.password),  # NOT plaintext
    ...
)
```

#### Endpoint: GET /api/v1/users/ (List Managers)
- [ ] Implement pagination (page, limit)
- [ ] Implement status filter
- [ ] Implement role filter
- [ ] Count total records
- [ ] Return UserListResponse with total
- [ ] Unit tests for filters and pagination
- [ ] Test maximum limit enforcement (100)

#### Endpoint: GET /api/v1/users/{user_id}
- [ ] Query user by ID
- [ ] Compute assigned_ghs array from GuestHouse.manager_id
- [ ] Return UserResponse with assigned_ghs
- [ ] Unit test for nonexistent user (404)

**Gap Fix (C6):** Frontend expects Manager.assignedGHs array. Implement:
```python
# In UserResponse, computed property
assigned_ghs = [gh.id for gh in user.guest_houses]
```

#### Endpoint: PUT /api/v1/users/{user_id} (Update Manager)
- [ ] Allow partial updates (all fields optional)
- [ ] If password provided, hash it
- [ ] If email provided, check uniqueness
- [ ] Return updated UserResponse
- [ ] Unit test for password update
- [ ] Unit test for email change conflict

#### Endpoint: DELETE /api/v1/users/{user_id} (Soft Delete)
- [ ] Check if user manages any active guest houses
- [ ] If yes, return 409 Conflict
- [ ] Set status = "inactive"
- [ ] Return 204 No Content
- [ ] Unit test for manager with active properties

---

## 🏠 Guest Houses Implementation

### Priority: HIGH

#### Endpoint: GET /api/v1/guest-houses/
- [ ] Apply status filter
- [ ] Apply city filter (case-insensitive LIKE)
- [ ] Implement pagination
- [ ] Include room_count in response
- [ ] **Manager Access**: Filter by user's assigned GHs
- [ ] **Admin Access**: See all GHs
- [ ] Unit tests for filters and pagination

**Gap Fix (C6):** Implement manager filtering
```python
if current_user.role == "manager":
    user = db.query(User).filter(User.id == current_user.id).first()
    gh_ids = [gh.id for gh in user.guest_houses]
    query = query.filter(GuestHouse.id.in_(gh_ids))
```

#### Endpoint: POST /api/v1/guest-houses/ (Create GH)
- [ ] Verify manager exists and has role=manager
- [ ] Create GuestHouse record
- [ ] Return GuestHouseResponse
- [ ] Unit test for nonexistent manager (404)
- [ ] Unit test for invalid manager role

#### Endpoint: GET /api/v1/guest-houses/{gh_id}
- [ ] Query GuestHouse by ID
- [ ] Include room count
- [ ] Include manager info
- [ ] Unit test for nonexistent GH (404)

#### Endpoint: PUT /api/v1/guest-houses/{gh_id}
- [ ] Allow partial updates
- [ ] If manager_id changed, update assignment
- [ ] Return updated GuestHouseResponse
- [ ] Unit test for manager reassignment

#### Endpoint: DELETE /api/v1/guest-houses/{gh_id}
- [ ] Check for active bookings
- [ ] Return 409 if found
- [ ] Set status = "inactive"
- [ ] Unit test for GH with active bookings

---

## 🛏️ Rooms Implementation

### Priority: HIGH

#### Endpoint: POST /api/v1/rooms/ (Create Room)
- [ ] Verify gh_id exists
- [ ] Create Room record
- [ ] **Auto-generate sections** based on bhk_count (A, B, C)
- [ ] Create RoomSection records
- [ ] Set sections to status=available
- [ ] Return RoomResponse
- [ ] Unit test for room section auto-generation

**Bug Fix (C7):** Strip local ID generation in frontend
```python
# Frontend should NOT generate "rm"+Date.now()
# Instead, use UUID from backend response
room_id = response.id
```

#### Endpoint: GET /api/v1/rooms/
- [ ] Filter by gh_id (required)
- [ ] Implement pagination
- [ ] Include sections in response
- [ ] Unit test for pagination

#### Endpoint: GET /api/v1/rooms/grid
- [ ] Return minimal data for layout canvas
- [ ] Include gridX, gridY, floor, number
- [ ] **Admin/Manager Access**: Only show accessible GHs
- [ ] Optimize query (no full model serializaton)

#### Endpoint: GET /api/v1/rooms/availability
- [ ] Parse checkin/checkout datetimes
- [ ] Query bookings with date range overlap
- [ ] Filter by statuses: pending, confirmed, checked_in
- [ ] Get sections not in conflicting bookings
- [ ] Return available_sections array
- [ ] Unit test for date range logic

#### Room Sections: POST, PATCH, DELETE
- [ ] Implement CRUD for sections
- [ ] Prevent deletion if section not available
- [ ] Unit test for deletion constraints

---

## 📅 Bookings Implementation

### Priority: CRITICAL

#### Endpoint: POST /api/v1/bookings/ (Create Booking)
- [ ] **Generate unique ref**: `GH-{year}-{uuid8hex}`
- [ ] **Book Fix (C4):** Use UUID-based ref with unique constraint (not SELECT COUNT+1)
- [ ] Verify all sections available for date range
- [ ] Create Booking record with status=pending
- [ ] Calculate pending_expires_at = now() + booking_expiry_hours
- [ ] Create BookingGuest records
- [ ] Update RoomSection status to pending_approval
- [ ] **TODO (C10):** Schedule background auto-rejection job
- [ ] Return BookingResponse
- [ ] **Security**: Validate date range (checkout > checkin)
- [ ] Unit test for section availability check

**Schema Fix (C5):** Handle section_id string mapping
```python
# BookingGuest.allocated_section = "A" (string)
# RoomSection.section_id = "A" (string)
# Query by filtering both room_id and section_id
section = db.query(RoomSection).filter(
    RoomSection.room_id == guest.allocated_room,
    RoomSection.section_id == guest.allocated_section,
).first()
```

**Schema Fix (C9):** Unify pickup/drop to per-guest level
```python
# Store in BookingGuest, not Booking
# Booking.pickup/drop are derived summary flags
```

#### Endpoint: GET /api/v1/bookings/ (List Bookings)
- [ ] Implement filters: gh_id, status, search
- [ ] Implement sorting: date_asc, date_desc
- [ ] Implement pagination
- [ ] **Manager Access**: Filter by assigned GHs
- [ ] Unit tests for all filters and sorts

#### Endpoint: PUT /api/v1/bookings/{id}/status (State Machine)
**Implement booking status transitions:**

```
pending → confirmed: section = booked, send email
         → rejected: section = available, rejection_reason required
         → cancelled: section = available

confirmed → checked_in: section = occupied, actual_checkin required
          → cancelled: section = available

checked_in → completed: section = maintenance, create auto-cleaning ticket
           → cancelled: section = available

pending (expired) → rejected: section = available (background job)
```

- [ ] Validate state transition is legal
- [ ] Validate required fields for transition
- [ ] Update section statuses accordingly
- [ ] For completed: create MaintenanceTicket for cleaning
- [ ] Send confirmation/rejection emails (TODO)
- [ ] Unit tests for each transition
- [ ] Unit tests for invalid transitions (409)

#### **TODO (C10): Implement Auto-Expiration**
- [ ] Create APScheduler/Celery job
- [ ] Run every minute to check expired pending bookings
- [ ] Auto-reject expired bookings
- [ ] Update section statuses back to available
- [ ] Log auto-rejections for audit
- [ ]**Note**: Frontend's 1s interval timer is not reliable; must be server-side

---

## 🔧 Maintenance Implementation

### Priority: MEDIUM

#### Endpoint: POST /api/v1/maintenance/
- [ ] Create MaintenanceTicket record
- [ ] Find RoomSection and set status = maintenance
- [ ] Block new bookings on that section
- [ ] Return MaintenanceResponse
- [ ] Unit test for section status update

#### Endpoint: GET /api/v1/maintenance/
- [ ] Implement filters: gh_id, status, category, priority
- [ ] Implement pagination
- [ ] Order by reported_at descending
- [ ] Unit tests for filters

#### Endpoint: POST /api/v1/maintenance/{id}/resolve
- [ ] Set status = resolved
- [ ] Set resolved_at = request.resolved_at or now()
- [ ] Calculate resolution_hours
- [ ] Set section status = available
- [ ] Clear guest_name and booking_ref from section
- [ ] Unit test for time calculation

#### Endpoint: DELETE /api/v1/maintenance/{id}
- [ ] Only allow deletion if status = open
- [ ] Return 409 if in_progress/resolved
- [ ] Unit test for delete constraints

---

## ⚙️ Settings Implementation

### Priority: MEDIUM

#### Endpoint: GET /api/v1/settings/
- [ ] Query singleton settings record
- [ ] If not found, create with defaults
- [ ] **CRITICAL:** Never return SMTP password in response
- [ ] Unit test for defaults

#### Endpoint: PUT /api/v1/settings/
- [ ] Allow partial updates
- [ ] **Bug Fix (C11):** Encrypt SMTP password before storage
  ```python
  from cryptography.fernet import Fernet
   cipher = Fernet(ENCRYPTION_KEY)
  encrypted = cipher.encrypt(smtp_pass.encode())
  settings.smtp_pass_encrypted = encrypted.decode()
  ```
- [ ] Validate time formats (HH:MM)
- [ ] Return SettingsResponse (no password)
- [ ] Unit test for SMTP encryption

---

## 📊 Reports Implementation

### Priority: LOW (Can be done last)

#### Endpoint: GET /api/v1/reports/admin/summary
- [ ] Count active guest houses
- [ ] Count total rooms
- [ ] Count active managers
- [ ] Count pending bookings
- [ ] Count monthly bookings (this month)
- [ ] Calculate overall occupancy rate
- [ ] Return AdminDashboardResponse
- [ ] Unit test for stat calculations

#### Endpoint: GET /api/v1/reports/gh/{id}/summary
- [ ] Get manager dashboard for GH
- [ ] Calculate occupancy rate for GH
- [ ] Count active bookings
- [ ] Count open/in_progress tickets
- [ ] Count upcoming checkins (next 3 days)
- [ ] Return ManagerDashboardResponse

#### Endpoint: GET /api/v1/reports/gh/{id}/occupancy
- [ ] Parse start_date and end_date (ISO format)
- [ ] For each day in range:
  - Count total rooms
  - Count booked rooms (booking overlap checks)
  - Calculate occupancy_pct
- [ ] Return array of daily data
- [ ] **Performance**: Index on Booking.checkin/checkout

#### Endpoint: GET /api/v1/reports/gh/{id}/maintenance
- [ ] Filter tickets by gh_id
- [ ] Apply status/category/date filters
- [ ] Group by category
- [ ] Return aggregated data
- [ ] Unit test for filtering

---

## 🧪 Testing Checklist

### Unit Tests (`tests/test_*.py`)
- [ ] test_auth.py
  - [ ] Valid login
  - [ ] Invalid password
  - [ ] Inactive user
  - [ ] Token refresh
  - [ ] Token expiration

- [ ] test_users.py
  - [ ] Create user with password hashing
  - [ ] List users with filters
  - [ ] Update user
  - [ ] Delete user with active assignments

- [ ] test_bookings.py
  - [ ] Create booking with section allocation
  - [ ] Status transitions (all state machines)
  - [ ] Availability check overlaps
  - [ ] Auto-expiration

- [ ] test_maintenance.py
  - [ ] Create ticket with section blocking
  - [ ] Resolve ticket with time calc
  - [ ] Delete constraints

### Integration Tests
- [ ] Login → Create Booking → Approve → Check-in → Check-out
- [ ] Manager can only see assigned guest houses
- [ ] Admin can see all guest houses
- [ ] Section status propagates correctly
- [ ] Auto-expiration works

### Manual Testing (Swagger UI)
- [ ] Test every endpoint in `/docs`
- [ ] Test with invalid tokens
- [ ] Test unauthorized access
- [ ] Test pagination limits
- [ ] Test date range validation

---

## 🔒 Security Checklist

### Before Production Deployment
- [ ] **C2**: Verify plaintext passwords removed (all hash_password calls)
- [ ] **C3**: Remove hardcoded admin credentials (move to DB seed)
- [ ] **C4**: Replace booking ref generation with UUID-based approach
- [ ] **C8**: Implement JWT refresh token rotation
- [ ] **C11**: Encrypt SMTP password with Fernet
- [ ] **C12**: Implement rate limiting on /auth/login (slowapi)
- [ ] [ ] Add HTTPS/TLS certificates
- [ ] [ ] Add request/response logging for audits
- [ ] [ ] Enable CORS only for production domain
- [ ] [ ] Setup database backups
- [ ] [ ] Use secrets manager (not .env files)
- [ ] [ ] Enable connection pooling
- [ ] [ ] Add API request/response size limits
- [ ] [ ] Implement token blacklist for logout

---

## 📈 Performance Optimization

### Database Optimization
- [ ] Index on User.email (for login)
- [ ] Index on Booking.gh_id, Booking.status
- [ ] Index on RoomSection.room_id, RoomSection.status
- [ ] Index on MaintenanceTicket.gh_id, MaintenanceTicket.status
- [ ] Composite index on Booking (gh_id, status, checkin)

### Query Optimization
- [ ] Use specific SELECT fields (not *)
- [ ] Eager load relationships (joinedload)
- [ ] Implement query caching for read-heavy endpoints

### Application Optimization
- [ ] Use connection pooling (done in database.py)
- [ ] Implement Redis caching for guest house list
- [ ] Implement async email sending
- [ ] Add request compression (gzip)

---

## 📝 Documentation Tasks

- [ ] Add docstring to every endpoint
- [ ] Add docstring to every function
- [ ] Add error response examples to each endpoint
- [ ] Update API_REFERENCE.md with implementation status
- [ ] Add example curl commands for testing
- [ ] Document rate limits for each endpoint
- [ ] Document pagination behavior
- [ ] Document state machine transitions with diagrams

---

## 🚀 Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] All endpoints documented
- [ ] All security checks done
- [ ] Database migrations created
- [ ] Environment variables configured
- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Monitoring setup

### Deployment
- [ ] Setup production database
- [ ] Run migrations
- [ ] Configure reverse proxy (nginx)
- [ ] Setup TLS certificates
- [ ] Setup monitoring/alerting
- [ ] Setup backup processes
- [ ] Deploy applicationon server
- [ ] Test health check endpoint
- [ ] Setup API documentation mirror

### Post-Deployment
- [ ] Monitor error logs
- [ ] Monitor performance metrics
- [ ] Test all critical flows
- [ ] Verify backups working
- [ ] Document any hot fixes

---

## 📞 Support & Questions

When implementing endpoints:

1. **Reference the skeleton code** in routers/
2. **Check API_REFERENCE.md** for exact requirements
3. **Follow existing patterns** (error handling, pagination, etc.)
4. **Write tests as you code** (TDD approach)
5. **Document as you go** (docstrings)

**Common Implementation Issues:**
- Section ID type mismatch (C5) → Use string labels, UUID PKs
- Booking ref conflicts (C4) → Use GH-YEAR-UUID format
- Manager assignment (C6) → Compute from GuestHouse.manager_id
- Auto-expiration (C10) → Implement APScheduler, not frontend timer

---

**Last Updated:** April 6, 2026  
**Total Endpoints Pending:** 36  
**Estimated Implementation Time:** 4-6 weeks with 2 developers  
**Next Review:** When 50% of endpoints complete
