GHMS 

Guest House Management System 

API Endpoints — Final Reference for Backend Build 

Bharat Infra Corp  ·  Stack: React + FastAPI + PostgreSQL  ·  Base URL: http://localhost:8000  ·  April 2026 

1. Document Summary 

This document is the authoritative, gap-analysed, final endpoint specification for the GHMS backend. It consolidates the original API Reference PDF, the CONTEXT.md frontend spec, and the uploaded Endpoints Docx, resolves all conflicts, and adds missing endpoints identified during gap analysis. 

 

Metric 

Value 

Total Endpoints (Final) 

36 

Currently Implemented (backend) 

13 

Missing — Must Build 

23 

Routers Missing Entirely 

5 (guest-houses, users, room-sections, settings, reports) 

Frontend Real API Calls 

0 — All mock/in-memory 

Critical Security Issues 

3 (hardcoded creds, plaintext passwords, no JWT refresh) 

 

🔴  All frontend pages currently use in-memory mock data. No endpoint integration exists. The backend team must implement all 36 endpoints before frontend wiring begins. 

 

 

2. Critical Gaps & Issues 

The following table documents all discovered discrepancies, security vulnerabilities, and missing implementations across the PDF reference, CONTEXT.md frontend spec, and uploaded Endpoints Docx. 

 

# 

Severity 

Issue 

Location 

Detail & Fix 

C1 

CRITICAL 

Zero API Integration 

AppContext.tsx / all pages 

All 36 endpoints must be wired via React Query. No data persists across sessions currently. 

C2 

CRITICAL 

Plaintext Passwords 

mockData.ts, AdminManagers.tsx 

Manager passwords stored in plaintext. POST /api/users/ must bcrypt-hash on creation. DB column: password_hash. 

C3 

CRITICAL 

Hardcoded Admin Creds 

AppContext.tsx 

admin@company.com / admin123 in source. Must move to seeded DB record with bcrypt hash. 

C4 

HIGH 

Race Condition on Booking Ref 

booking_service.py 

SELECT COUNT+1 is non-atomic. Use DB sequence or UUID-based ref (e.g. GH-2026-XXXX) with unique constraint. 

C5 

HIGH 

section_id Type Mismatch 

schemas/booking.py 

Frontend sends section_id as string ("A","B"). Backend Booking model uses UUID FK. Mapping layer required. 

C6 

HIGH 

Manager M:N vs 1:N Mismatch 

types.ts vs DB schema 

Frontend Manager.assignedGHs[] is array (M:N) but DB has single manager_id FK on guest_houses. Need junction table or FK array. 

C7 

HIGH 

Room ID Collision 

AdminRoomLayoutBuilder.tsx 

Frontend generates "rm"+Date.now() locally. Will conflict with UUID PKs from backend. Strip local ID generation on integration. 

C8 

HIGH 

No JWT Refresh Token 

auth flow 

No /api/auth/refresh endpoint. Access tokens will expire mid-session. Implement refresh token rotation. 

C9 

HIGH 

Per-guest vs Per-booking Logistics 

types.ts, BookingOut 

Frontend has pickup/drop at both booking level AND per-guest. Backend only supports per-booking. Align schema. 

C10 

MEDIUM 

No Booking Auto-Expiry Backend 

booking_service.py 

Frontend runs a 1s interval timer. Backend needs a Celery/APScheduler job to auto-reject expired pending bookings. 

C11 

MEDIUM 

SMTP Password in Settings 

AdminSettings.tsx 

smtp_pass stored as plain text in DB. Must encrypt at rest (e.g. Fernet symmetric encryption). 

C12 

MEDIUM 

No Rate Limiting 

routers/ 

Login endpoint has no brute-force protection. Add slowapi rate limiter: 5 attempts/min on /api/auth/login. 

C13 

LOW 

No Pagination on Grid Endpoint 

GET /api/rooms/grid 

Grid endpoint returns all rooms for layout canvas. Fine for now but needs limit if properties scale. 

 

 

3. Auth Module 

JWT-based authentication. Access token expiry: 8 hours (configurable). Stateless logout — client discards token. Refresh token rotation added (gap fix C8). 

 

Method 

Endpoint 

Description 

Status 

POST 

/api/auth/login 

Authenticate user with email+password. Returns JWT access_token, refresh_token, and user object with role. 

MISSING 

POST 

/api/auth/logout 

Stateless logout — client discards token. No server-side blacklist required unless refresh token revocation needed. 

MISSING 

POST 

/api/auth/refresh 

Exchange a valid refresh_token for a new access_token. Implements token rotation (gap fix C8). 

MISSING 

GET 

/api/auth/me 

Verify current token and return authenticated user object (id, name, email, role). Used on app load to restore session. 

MISSING 

 

POST /api/auth/login — Request / Response 

Parameter 

Type 

Required 

Description 

email 

string 

Yes 

User email address 

password 

string 

Yes 

Plain-text password (bcrypt-verified against hash in DB) 

 

Response 200: { access_token, refresh_token, token_type: "bearer", expires_in: 28800, user: { id, name, email, role } } 

Response 401: { detail: "Invalid credentials" } 

⚠  Admin credentials must be seeded in DB with bcrypt hash. Never hardcode in source (gap fix C3). 

 

 

4. Guests Module 

Guest records are created during booking creation. A guest record may be referenced across multiple bookings (returning guests). 

 

Method 

Endpoint 

Description 

Status 

POST 

/api/guests/ 

Create a new guest record. 

IMPLEMENTED 

GET 

/api/guests/ 

List guests with search + pagination. Query: search (name/phone), page, limit. 

IMPLEMENTED 

GET 

/api/guests/{id} 

Fetch a single guest by ID. 

MISSING 

PUT 

/api/guests/{id} 

Update guest details (name, phone, email, company, type, empId, gender). 

MISSING 

 

GET /api/guests/ — Query Parameters 

Parameter 

Type 

Required 

Description 

search 

string 

No 

Case-insensitive match on name or phone 

page 

int 

No 

Page number (default: 1) 

limit 

int 

No 

Results per page (default: 20, max: 100) 

 

 

5. Guest Houses Module 

🔴  Entire router MISSING. Admin panel cannot function without these endpoints. 

 

Method 

Endpoint 

Description 

Status 

GET 

/api/guest-houses/ 

List all guest houses. Also used for GH selector dropdown across all pages. Supports optional filter: status, city. 

MISSING 

POST 

/api/guest-houses/ 

Create a new guest house. Fields: name, city, address, floors, manager_id (FK to users), status. 

MISSING 

GET 

/api/guest-houses/{id} 

Fetch single guest house with room count and manager info. 

MISSING 

PUT 

/api/guest-houses/{id} 

Update guest house details or reassign manager_id. Changing manager_id must update the manager's assignedGHs array. 

MISSING 

DELETE 

/api/guest-houses/{id} 

Soft-delete a guest house. Block if active bookings exist (status: confirmed or checked_in). 

MISSING 

 

POST /api/guest-houses/ — Request Body 

Parameter 

Type 

Required 

Description 

name 

string 

Yes 

Guest house display name (e.g. "Mumbai GH") 

city 

string 

Yes 

City where the property is located 

address 

string 

Yes 

Full street address 

floors 

int 

Yes 

Number of floors (used by room layout builder) 

manager_id 

uuid 

Yes 

FK to users table. Manager must have role=manager and status=active. 

status 

enum: active|inactive 

Yes 

Inactive GHs hidden from manager selection dropdown 

 

⚠  Manager M:N vs 1:N gap (C6): Frontend Manager.assignedGHs[] implies M:N. Recommended fix: add a manager_guest_houses junction table. Alternatively, keep single manager_id FK on guest_houses and derive assignedGHs[] as a computed array on GET /api/users/{id}. 

 

 

6. Users / Managers Module 

🔴  Entire router MISSING. Managers currently hardcoded in mockData.ts with plaintext passwords — must be replaced entirely. 

 

Method 

Endpoint 

Description 

Status 

GET 

/api/users/ 

List all users (managers). Supports filter: status, role. Returns name, empId, email, phone, assignedGHs, status. Never returns password_hash. 

MISSING 

POST 

/api/users/ 

Create manager account. Backend bcrypt-hashes the password before persisting. Returns created user without password_hash. 

MISSING 

GET 

/api/users/{id} 

Fetch single user by ID. Includes computed assignedGHs array. 

MISSING 

PUT 

/api/users/{id} 

Update manager details or toggle active/inactive. Password change optional — only hash if new password provided. 

MISSING 

DELETE 

/api/users/{id} 

Soft-delete (set status=inactive). Block if user is primary manager of any active guest house. 

MISSING 

 

POST /api/users/ — Request Body 

Parameter 

Type 

Required 

Description 

name 

string 

Yes 

Full name of the manager 

emp_id 

string 

Yes 

Employee ID (unique, e.g. "EMP042") 

email 

string (email) 

Yes 

Login email — must be unique across all users 

phone 

string 

Yes 

10-digit mobile number 

password 

string 

Yes 

Temporary password — backend bcrypt-hashes before storing. Never stored plaintext. 

role 

enum: admin|manager 

Yes 

User role — controls access to admin vs manager routes 

status 

enum: active|inactive 

Yes 

Inactive users cannot log in 

 

 

7. Rooms Module 

 

Method 

Endpoint 

Description 

Status 

GET 

/api/rooms/ 

List all rooms for a guest house (with sections). Query: gh_id (required). 

IMPLEMENTED 

GET 

/api/rooms/{room_id} 

Get a single room with all its sections and current section statuses. 

IMPLEMENTED 

GET 

/api/rooms/availability 

Check section availability for a date range. Returns available rooms/sections. 

IMPLEMENTED 

GET 

/api/rooms/grid 

Return rooms with gridX/gridY for the visual layout canvas. Query: gh_id. 

MISSING 

POST 

/api/rooms/ 

Create a new room under a guest house. 

MISSING 

PUT 

/api/rooms/{room_id} 

Update room details: number, floor, gridX, gridY, bhkCount, amenities. 

MISSING 

DELETE 

/api/rooms/{room_id} 

Delete room. Block if any section has status != available. 

MISSING 

 

GET /api/rooms/ — Query Parameters 

Parameter 

Type 

Required 

Description 

gh_id 

uuid 

Yes 

Filter rooms by guest house ID 

 

GET /api/rooms/availability — Query Parameters 

Parameter 

Type 

Required 

Description 

gh_id 

uuid 

Yes 

Guest house to check availability in 

checkin 

ISO datetime 

Yes 

Check-in datetime 

checkout 

ISO datetime 

Yes 

Check-out datetime 

Conflict logic: booking.status IN (pending, confirmed, checked_in) AND date range overlap. 

 

POST /api/rooms/ — Request Body 

Parameter 

Type 

Required 

Description 

gh_id 

uuid 

Yes 

Guest house this room belongs to 

number 

string 

Yes 

Room number (e.g. "101", "G01") 

floor 

int 

Yes 

Floor number 

grid_x 

int 

Yes 

X position on visual layout grid 

grid_y 

int 

Yes 

Y position on visual layout grid 

bhk_count 

int (1–3) 

Yes 

1=single, 2=double, 3=triple — determines number of sections created 

amenities 

string[] 

No 

e.g. ["WiFi", "AC", "TV", "Kitchenette"] 

⚠  Room IDs gap (C7): Strip all local "rm"+Date.now() ID generation in AdminRoomLayoutBuilder.tsx. Use UUID from backend response on creation. 

 

 

8. Room Sections Module 

🔴  Entire router MISSING. Required for AdminRoomLayoutBuilder to function. 

 

Method 

Endpoint 

Description 

Status 

POST 

/api/room-sections/ 

Create a room section (sectionId A/B/C, label, bedType) under a room. 

MISSING 

PATCH 

/api/room-sections/{section_id} 

Update section label, bedType, or status. Status changes propagate to booking availability. 

MISSING 

DELETE 

/api/room-sections/{section_id} 

Delete a section. Block if section status != available. 

MISSING 

 

POST /api/room-sections/ — Request Body 

Parameter 

Type 

Required 

Description 

room_id 

uuid 

Yes 

Parent room this section belongs to 

section_id 

string ("A"/"B"/"C") 

Yes 

Section identifier within the room. Also resolves C5 type mismatch: backend stores this string label alongside a UUID PK. 

label 

string 

Yes 

Display label (e.g. "Section A", "Bed 1") 

bed_type 

enum: single|double|twin 

Yes 

Bed configuration in this section 

⚠  C5 fix: The section_id string ("A","B","C") is a label field. The DB record uses a UUID PK. Booking allocation sends the string label, which the backend maps to the UUID FK before persisting. 

 

 

9. Bookings Module 

 

Method 

Endpoint 

Description 

Status 

POST 

/api/bookings/ 

Create multi-guest booking (grouped). Generates unique booking ref. Sets pending status. Sets pendingExpiresAt based on booking_expiry_hours setting. 

IMPLEMENTED 

GET 

/api/bookings/ 

List bookings with filters, sort, pagination. 

IMPLEMENTED 

GET 

/api/bookings/{booking_id} 

Get booking detail with logistics (pickup/drop per guest). 

IMPLEMENTED 

PUT 

/api/bookings/{booking_id}/status 

Transition booking status (see status flow table below). 

IMPLEMENTED 

DELETE 

/api/bookings/{booking_id} 

Cancel booking (soft delete). Sets status=cancelled. Returns sections to available. 

IMPLEMENTED 

 

GET /api/bookings/ — Query Parameters 

Parameter 

Type 

Required 

Description 

gh_id 

uuid 

No 

Filter by guest house 

status 

enum 

No 

pending | confirmed | checked_in | completed | rejected | cancelled 

search 

string 

No 

Match booking ref or guest name 

sort 

string 

No 

date_desc (default) | date_asc | time_asc | time_desc 

page 

int 

No 

Page number (default: 1) 

limit 

int 

No 

Results per page (default: 20, max: 100) 

 

POST /api/bookings/ — Key Fields 

Parameter 

Type 

Required 

Description 

gh_id 

uuid 

Yes 

Target guest house 

checkin 

ISO datetime 

Yes 

Check-in date/time 

checkout 

ISO datetime 

Yes 

Check-out date/time 

purpose 

string 

Yes 

e.g. "Project Work", "Family Visit" 

occupancy_type 

enum: corporate|personal|other 

Yes 

Booking category 

guests 

BookingGuest[] 

Yes 

Array of guest objects (see Guests Module for guest fields). Each guest includes allocated_room, allocated_section, pickup, drop. 

pickup 

boolean 

No 

Whether pickup logistics are required (booking level) 

drop 

boolean 

No 

Whether drop logistics are required (booking level) 

⚠  C9 fix: Unify pickup/drop to per-guest level only in the DB. The booking-level pickup/drop booleans are summary flags for display — derive them from guests[].pickup != null. 

⚠  C4 fix: Replace SELECT COUNT+1 booking ref generation with: f"GH-{year}-{uuid4().hex[:8].upper()}" with a unique DB constraint on ref column. 

 

Booking Status Transitions 

From 

To 

Section Side Effect 

Notes 

pending 

confirmed 

section → booked 

Sends confirmation email per guest (SMTP) 

pending 

rejected 

section → available 

rejection_reason required (min 10 chars) 

pending 

cancelled 

section → available 

Cancellation by requester 

confirmed 

checked_in 

section → occupied 

Sets actual_checkin timestamp 

confirmed 

cancelled 

section → available 

Cancellation after confirmation 

checked_in 

completed 

section → maintenance 

Auto-creates Post-checkout Cleaning ticket 

any 

cancelled 

section → available 

Admin override cancel 

pending (expired) 

rejected 

section → available 

Auto-rejection by background job (booking_expiry_hours) 

 

PUT /api/bookings/{id}/status — Request Body 

Parameter 

Type 

Required 

Description 

status 

enum 

Yes 

Target status (must be a valid transition from current status — see table above) 

rejection_reason 

string (min 10 chars) 

No 

Required when transitioning to rejected 

actual_checkin 

ISO datetime 

No 

Required when transitioning to checked_in 

actual_checkout 

ISO datetime 

No 

Required when transitioning to completed 

⚠  C10 fix: Backend must run an APScheduler / Celery Beat job every minute to auto-reject pending bookings where pending_expires_at < now(). Do not rely solely on frontend timer. 

 

 

10. Maintenance Module 

 

Method 

Endpoint 

Description 

Status 

POST 

/api/maintenance/ 

Create maintenance ticket. Sets section.status → maintenance, blocking new bookings on that section. 

IMPLEMENTED 

GET 

/api/maintenance/ 

List tickets with filters. Query: gh_id, status, category, priority, page, limit. 

IMPLEMENTED 

GET 

/api/maintenance/{ticket_id} 

Fetch single maintenance ticket by ID. 

MISSING 

PUT 

/api/maintenance/{ticket_id} 

Update ticket status/details. On status=resolved: sets section.status → available, resolved_at = now(), calculates resolution_hours. 

IMPLEMENTED 

DELETE 

/api/maintenance/{ticket_id} 

Delete a ticket. Only allowed if status=open. 

MISSING 

 

POST /api/maintenance/ — Request Body 

Parameter 

Type 

Required 

Description 

gh_id 

uuid 

Yes 

Guest house where the issue is 

room_id 

uuid 

Yes 

Room with the issue 

section_id 

string ("A"/"B"/"C") 

Yes 

Section with the issue 

floor 

int 

Yes 

Floor number (denormalized for quick filtering) 

category 

enum 

Yes 

Electrical | Plumbing | AC/HVAC | Furniture | Post-checkout Cleaning | Pest Control | Appliances | Other 

priority 

enum: Low|Medium|High 

Yes 

Urgency of the ticket 

description 

string 

Yes 

Detailed description of the issue 

 

 

11. Settings Module 

🔴  Entire router MISSING. Settings currently stored only in React Context — lost on page reload. 

 

Method 

Endpoint 

Description 

Status 

GET 

/api/settings/ 

Fetch all system settings. Returns one settings record (singleton table). Admin only. 

MISSING 

PUT 

/api/settings/ 

Update system settings. Partial update supported. Admin only. SMTP password must be encrypted before persist. 

MISSING 

 

Settings Fields 

Field 

Type 

Description 

company_name 

str 

Company display name 

checkin_time 

time (HH:MM) 

Default check-in time 

checkout_time 

time (HH:MM) 

Default check-out time 

cleaning_buffer_mins 

int 

Buffer in minutes after checkout before next booking allowed 

booking_expiry_hours 

int 

Hours before a pending booking is auto-rejected by background job 

smtp_email 

str 

From address for confirmation/rejection emails 

smtp_host 

str 

SMTP server hostname 

smtp_port 

int (default 587) 

SMTP server port 

smtp_user 

str 

SMTP auth username 

smtp_pass 

str (encrypted at rest) 

SMTP auth password — store encrypted via Fernet, never plaintext 

dos_and_donts 

text / HTML 

Guest house rules displayed to guests on confirmation email 

 

 

12. Reports Module 

🔴  Entire module MISSING. Not documented in original PDF. Added from CONTEXT.md frontend spec gap analysis. Required by AdminReports.tsx, ManagerReports.tsx, AdminDashboard.tsx, and ManagerDashboard.tsx. 

 

Method 

Endpoint 

Description 

Status 

GET 

/api/reports/admin/summary 

Admin dashboard KPIs: total GHs, rooms, managers, pending approvals, monthly bookings, overall occupancy rate 

MISSING 

GET 

/api/reports/gh/{gh_id}/summary 

Manager dashboard KPIs for a single guest house: occupancy%, active bookings, open tickets 

MISSING 

GET 

/api/reports/gh/{gh_id}/occupancy 

Daily occupancy % over a date range. Query: start_date, end_date (ISO). Returns [{date, occupancy_pct, rooms_booked, rooms_available}] 

MISSING 

GET 

/api/reports/gh/{gh_id}/maintenance 

Maintenance ticket summary for a GH over a date range. Grouped by category and status. 

MISSING 

 

GET /api/reports/gh/{gh_id}/occupancy — Query Parameters 

Parameter 

Type 

Required 

Description 

start_date 

ISO date 

Yes 

Start of reporting range 

end_date 

ISO date 

Yes 

End of reporting range 

Response: [{ date: "2026-04-01", occupancy_pct: 75.0, rooms_booked: 6, rooms_available: 2 }] 

 

 

13. Frontend Page → API Mapping 

Every frontend page and its required API calls. All pages currently use mock data — none are wired to real endpoints. 

 

Frontend Page 

API Calls Required 

Integration Status 

LoginPage.tsx 

POST /api/auth/login 

MISSING 

AdminDashboard.tsx 

GET /api/bookings/?status=pending, GET /api/guest-houses/, GET /api/reports/admin/summary 

MISSING 

AdminGuestHouses.tsx 

GET/POST/PUT/DELETE /api/guest-houses/ 

MISSING 

AdminManagers.tsx 

GET/POST/PUT/DELETE /api/users/ 

MISSING 

AdminPendingApprovals.tsx 

GET /api/bookings/?status=pending, PUT /api/bookings/{id}/status 

MISSING 

AdminRoomLayoutBuilder.tsx 

GET /api/guest-houses/, GET/POST/PUT/DELETE /api/rooms/, POST/PATCH/DELETE /api/room-sections/, GET /api/rooms/grid 

MISSING 

AdminReports.tsx 

GET /api/reports/admin/summary, GET /api/bookings/, GET /api/maintenance/ 

MISSING 

AdminSettings.tsx 

GET/PUT /api/settings/ 

MISSING 

ManagerDashboard.tsx 

GET /api/bookings/?gh_id=, GET /api/rooms/?gh_id=, GET /api/maintenance/?gh_id=, GET /api/reports/gh/{id}/summary 

MISSING 

ManagerRoomGrid.tsx 

GET /api/rooms/?gh_id=, GET /api/rooms/grid?gh_id=, PUT /api/bookings/{id}/status 

MISSING 

ManagerBookings.tsx 

GET /api/bookings/, PUT /api/bookings/{id}/status, DELETE /api/bookings/{id} 

MISSING 

ManagerNewBooking.tsx 

POST /api/bookings/, GET /api/rooms/availability, GET /api/guests/ 

MISSING 

ManagerMaintenance.tsx 

GET/POST /api/maintenance/, PUT /api/maintenance/{id} 

MISSING 

ManagerReports.tsx 

GET /api/reports/gh/{id}/occupancy, GET /api/reports/gh/{id}/maintenance 

MISSING 

 

 

14. Final Complete Endpoint List (36 Total) 

Definitive ordered list for backend build prioritisation. 

 

# 

Method 

Endpoint 

Module 

Status 

Priority 

1 

POST 

/api/auth/login 

Auth 

MISSING 

HIGH 

2 

POST 

/api/auth/logout 

Auth 

MISSING 

HIGH 

3 

POST 

/api/auth/refresh 

Auth 

MISSING 

HIGH 

4 

GET 

/api/auth/me 

Auth 

MISSING 

HIGH 

5 

POST 

/api/guests/ 

Guests 

IMPLEMENTED 

HIGH 

6 

GET 

/api/guests/ 

Guests 

IMPLEMENTED 

HIGH 

7 

GET 

/api/guests/{id} 

Guests 

MISSING 

MEDIUM 

8 

PUT 

/api/guests/{id} 

Guests 

MISSING 

MEDIUM 

9 

GET 

/api/guest-houses/ 

Guest Houses 

MISSING 

HIGH 

10 

POST 

/api/guest-houses/ 

Guest Houses 

MISSING 

HIGH 

11 

GET 

/api/guest-houses/{id} 

Guest Houses 

MISSING 

HIGH 

12 

PUT 

/api/guest-houses/{id} 

Guest Houses 

MISSING 

HIGH 

13 

DELETE 

/api/guest-houses/{id} 

Guest Houses 

MISSING 

MEDIUM 

14 

GET 

/api/users/ 

Users 

MISSING 

HIGH 

15 

POST 

/api/users/ 

Users 

MISSING 

HIGH 

16 

GET 

/api/users/{id} 

Users 

MISSING 

HIGH 

17 

PUT 

/api/users/{id} 

Users 

MISSING 

HIGH 

18 

DELETE 

/api/users/{id} 

Users 

MISSING 

MEDIUM 

19 

GET 

/api/rooms/ 

Rooms 

IMPLEMENTED 

HIGH 

20 

POST 

/api/rooms/ 

Rooms 

MISSING 

HIGH 

21 

GET 

/api/rooms/{room_id} 

Rooms 

IMPLEMENTED 

HIGH 

22 

PUT 

/api/rooms/{room_id} 

Rooms 

MISSING 

MEDIUM 

23 

DELETE 

/api/rooms/{room_id} 

Rooms 

MISSING 

LOW 

24 

GET 

/api/rooms/availability 

Rooms 

IMPLEMENTED 

HIGH 

25 

GET 

/api/rooms/grid 

Rooms 

MISSING 

LOW 

26 

POST 

/api/room-sections/ 

Room Sections 

MISSING 

HIGH 

27 

PATCH 

/api/room-sections/{section_id} 

Room Sections 

MISSING 

MEDIUM 

28 

DELETE 

/api/room-sections/{section_id} 

Room Sections 

MISSING 

LOW 

29 

POST 

/api/bookings/ 

Bookings 

IMPLEMENTED 

HIGH 

30 

GET 

/api/bookings/ 

Bookings 

IMPLEMENTED 

HIGH 

31 

GET 

/api/bookings/{booking_id} 

Bookings 

IMPLEMENTED 

HIGH 

32 

PUT 

/api/bookings/{booking_id}/status 

Bookings 

IMPLEMENTED 

HIGH 

33 

DELETE 

/api/bookings/{booking_id} 

Bookings 

IMPLEMENTED 

HIGH 

34 

POST 

/api/maintenance/ 

Maintenance 

IMPLEMENTED 

HIGH 

35 

GET 

/api/maintenance/ 

Maintenance 

IMPLEMENTED 

HIGH 

36 

GET 

/api/maintenance/{ticket_id} 

Maintenance 

MISSING 

MEDIUM 

37 

PUT 

/api/maintenance/{ticket_id} 

Maintenance 

IMPLEMENTED 

HIGH 

38 

DELETE 

/api/maintenance/{ticket_id} 

Maintenance 

MISSING 

LOW 

39 

GET 

/api/settings/ 

Settings 

MISSING 

MEDIUM 

40 

PUT 

/api/settings/ 

Settings 

MISSING 

MEDIUM 

41 

GET 

/api/reports/admin/summary 

Reports 

MISSING 

MEDIUM 

42 

GET 

/api/reports/gh/{gh_id}/summary 

Reports 

MISSING 

MEDIUM 

43 

GET 

/api/reports/gh/{gh_id}/occupancy 

Reports 

MISSING 

MEDIUM 

44 

GET 

/api/reports/gh/{gh_id}/maintenance 

Reports 

MISSING 

LOW 

 

 

15. Standard Response Envelope & Error Codes 

All endpoints follow a consistent response structure. 

 

Success Response 

{ "success": true, "data": <payload>, "meta": { "page": 1, "limit": 20, "total": 145 } } 

 

Error Response 

{ "success": false, "error": { "code": "<ERROR_CODE>", "message": "<human-readable>", "details": {} } } 

 

Error Code 

HTTP 

When to Use 

VALIDATION_ERROR 

422 

Request body or query params fail validation 

UNAUTHORIZED 

401 

No/invalid/expired JWT token 

FORBIDDEN 

403 

Valid token but insufficient role (e.g. manager accessing admin route) 

NOT_FOUND 

404 

Resource with given ID does not exist 

CONFLICT 

409 

Booking overlap, duplicate email, active booking blocks delete 

INVALID_TRANSITION 

422 

Attempted status transition not in the allowed flow 

SERVER_ERROR 

500 

Unhandled server exception — return generic message, log full stack internally 

 

 

16. Implementation Notes for FastAPI Backend 

 

Auth & Security 

Use python-jose for JWT. Use passlib[bcrypt] for password hashing. Add slowapi rate limiter on /api/auth/login (5 req/min per IP). Store refresh tokens in DB for revocation support. 

 

CORS 

Enable CORS for http://localhost:8080 (Vite dev) and production domain. Allow: Authorization, Content-Type headers. 

 

Database 

Use Alembic for migrations. All IDs are UUID v4. Use updated_at timestamp on all tables (auto-updated via trigger or SQLAlchemy event). Add DB-level unique constraints on: users.email, users.emp_id, bookings.ref. 

 

Background Jobs 

Use APScheduler (or Celery + Redis for production scale) for: (a) auto-reject expired pending bookings every 60s, (b) send reminder emails. 

 

Email 

Use aiosmtplib for async SMTP. Confirmation emails sent on pending→confirmed. Rejection emails sent on pending→rejected. SMTP config loaded from settings table, not .env. 

 

Pagination 

All list endpoints return: { data: [], meta: { page, limit, total, total_pages } }. Default limit=20, max=100. 

 

File Structure 

Recommended router files: auth.py, guests.py, guest_houses.py, users.py, rooms.py, room_sections.py, bookings.py, maintenance.py, settings.py, reports.py 

 

Timezone 

Frontend sends ISO 8601 strings. Store all datetimes as UTC in DB. Return UTC. Let frontend handle display timezone conversion. 

 

OpenAPI Docs 

FastAPI auto-generates /docs (Swagger UI) and /redoc. Tag all routers: tags=["Auth"], tags=["Bookings"], etc. Add response_model to every endpoint. 

 

 

GHMS API Final Reference  ·  Bharat Infra Corp  ·  April 2026  ·  React + FastAPI + PostgreSQL  ·  44 Endpoints Total 