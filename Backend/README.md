# GHMS Backend - FastAPI Server

Guest House Management System backend built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL**.
**⚡ [Quick Start](./QUICKSTART.md) — Get running in 5 minutes!**  
**🔧 [Database Optional](./DATABASE_OPTIONAL.md) — Develop without PostgreSQL**
[← Go to Frontend Context](../Frontend/CONTEXT.md) | [← API Reference](./GHMS_Final_API_Reference.md) | [Contributing Guide →](./CONTRIBUTING.md)

## Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- pip or poetry

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env file
cp .env.example .env
# Edit .env with your database credentials and JWT secret

# 3. Create PostgreSQL database
createdb ghms_db

# 4. Run database migrations (Alembic)
alembic upgrade head

# 5. Start development server
python main.py
# Or use uvicorn directly:
# uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server runs at `http://localhost:8000`

### Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI Schema: `http://localhost:8000/api/v1/openapi.json`

---

## Project Structure

```
Backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application factory
│   ├── database.py                # SQLAlchemy setup
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py            # Environment configuration
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py              # SQLAlchemy ORM models
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic validation schemas
│   │
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py                # Authentication endpoints
│   │   ├── users.py               # Manager management
│   │   ├── guest_houses.py        # Guest house CRUD
│   │   ├── rooms.py               # Room and section management
│   │   ├── bookings.py            # Booking operations
│   │   ├── maintenance.py         # Maintenance tickets
│   │   └── settings_reports.py    # Settings and reports
│   │
│   ├── services/                  # Business logic layer (placeholder)
│   │   └── __init__.py
│   │
│   ├── middleware/                # Custom middleware (placeholder)
│   │   └── __init__.py
│   │
│   ├── dependencies/
│   │   ├── __init__.py
│   │   └── auth.py                # Authentication dependencies
│   │
│   └── utils/
│       ├── __init__.py
│       └── security.py            # Password hashing, JWT tokens
│
├── alembic/                       # Database migrations (to be created)
│   ├── versions/
│   └── env.py
│
├── tests/                         # Test suite (to be created)
│   ├── __init__.py
│   └── conftest.py
│
├── main.py                        # Application entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── README.md                      # This file
└── GHMS_Final_API_Reference.md   # Complete API specification
```

---

## Architecture Overview

### Layered Architecture

```
FastAPI Routes (routers/)
        ↓
  Pydantic Schemas (validation)
        ↓
     Services (business logic) [TODO]
        ↓
SQLAlchemy Models (ORM)
        ↓
   PostgreSQL Database
```

### Authentication Flow

```
1. Client sends credentials → POST /api/v1/auth/login
2. Backend verifies password against bcrypt hash
3. Backend issues JWT (access + refresh tokens)
4. Client stores tokens securely
5. Client includes access token in Authorization header
6. Backend verifies JWT on protected routes
7. Token expires after 8 hours
8. Client uses refresh token to get new access token
```

### Request/Response Cycle

```
HTTP Request
    ↓
Pydantic Schema Validation (schemas.py)
    ↓
Dependency Injection (dependencies/auth.py)
    → JWT verification
    → Role-based access control
    ↓
Route Handler (routers/*.py)
    → Query SQLAlchemy models
    → Business logic
    → Update database
    ↓
Pydantic Response Serialization
    ↓
HTTP Response (JSON)
```

---

## Key Components

### 1. Database Models (`app/models/models.py`)

**Entities:**
- `User` — Admin and manager accounts (role=admin|manager)
- `GuestHouse` — Properties managed by users
- `Room` — Physical rooms in properties
- `RoomSection` — Allocated sections within rooms (A/B/C)
- `Booking` — Guest reservations with status state machine
- `BookingGuest` — Individual guests in bookings
- `MaintenanceTicket` — Facility issues
- `Settings` — System-wide configuration (singleton)

**Key Features:**
- UUID primary keys for security
- Enums for statuses (BookingStatus, RoomSectionStatus, etc.)
- Automatic timestamps (created_at, updated_at)
- Cascading deletes where appropriate
- Unique constraints on business keys

### 2. Pydantic Schemas (`app/schemas/schemas.py`)

**Request Schemas:** Validate incoming data
- `LoginRequest`, `UserCreateRequest`, `BookingCreateRequest`, etc.

**Response Schemas:** Serialize outgoing data
- `UserResponse`, `BookingResponse`, `MaintenanceResponse`, etc.

**Benefits:**
- Type safety
- Input validation
- API documentation
- Never expose sensitive fields (e.g., password_hash)

### 3. API Routers (`app/routers/`)

**Modules:**
- `auth.py` — Login, logout, refresh, current user
- `users.py` — Manager CRUD
- `guest_houses.py` — Property management
- `rooms.py` — Room and section management
- `bookings.py` — Booking lifecycle
- `maintenance.py` — Issue tracking
- `settings_reports.py` — Configuration and analytics

**Features:**
- Role-based access control (admin vs manager)
- Pagination with limit/offset
- Filtering and sorting
- Consistent error handling
- Comprehensive docstrings

### 4. Security (`app/utils/security.py`)

**Features:**
- bcrypt password hashing (12 rounds)
- JWT token generation and validation
- Token refresh with rotation
- Stateless authentication
- Password verification utilities

**Important:**
```python
# Password hashing (one-way)
hashed = hash_password("user_password")

# JWT token creation
token = create_access_token(
    user_id=str(uuid),
    role="manager",
    email="user@company.com"
)

# Token verification
payload = decode_token(token)
```

### 5. Dependencies (`app/dependencies/auth.py`)

**Dependency Injection Pattern:**
```python
from fastapi import Depends
from app.dependencies import get_current_user

@router.get("/me")
async def get_profile(current_user = Depends(get_current_user)):
    return current_user
```

**Available Dependencies:**
- `get_current_user()` — Verify JWT and get user
- `require_admin()` — Admin-only routes
- `require_manager()` — Manager or admin routes
- `get_db()` — Database session (auto-injected)

---

## API Endpoints Overview

### Authentication (8 routes) rahul
- `POST /api/v1/auth/login` — Login with email/password
- `POST /api/v1/auth/logout` — Logout (stateless)
- `POST /api/v1/auth/refresh` — Refresh access token
- `GET /api/v1/auth/me` — Get current user

### Users (5 routes) rachna
- `GET /api/v1/users/` — List managers (admin)
- `POST /api/v1/users/` — Create manager (admin)
- `GET /api/v1/users/{id}` — Get manager (admin)
- `PUT /api/v1/users/{id}` — Update manager (admin)
- `DELETE /api/v1/users/{id}` — Delete manager (admin)

### Guest Houses (5 routes) rahul
- `GET /api/v1/guest-houses/` — List (paginated)
- `POST /api/v1/guest-houses/` — Create (admin)
- `GET /api/v1/guest-houses/{id}` — Get details
- `PUT /api/v1/guest-houses/{id}` — Update (admin)
- `DELETE /api/v1/guest-houses/{id}` — Delete (admin)

### Rooms (7 routes) gokul
- `GET /api/v1/rooms/` — List rooms
- `POST /api/v1/rooms/` — Create room (admin)
- `GET /api/v1/rooms/{id}` — Get room with sections
- `PUT /api/v1/rooms/{id}` — Update room (admin)
- `DELETE /api/v1/rooms/{id}` — Delete room (admin)
- `GET /api/v1/rooms/grid` — Layout canvas data
- `GET /api/v1/rooms/availability` — Check date availability

### Room Sections (3 routes) gokul
- `POST /api/v1/room-sections/` — Create section (admin)
- `PATCH /api/v1/room-sections/{id}` — Update section (admin)
- `DELETE /api/v1/room-sections/{id}` — Delete section (admin)

### Bookings (5 routes) rachna
- `GET /api/v1/bookings/` — List bookings (paginated)
- `POST /api/v1/bookings/` — Create multi-guest booking
- `GET /api/v1/bookings/{id}` — Get booking details
- `PUT /api/v1/bookings/{id}/status` — State machine transitions
- `DELETE /api/v1/bookings/{id}` — Cancel booking

### Maintenance (6 routes) hrutunjay
- `GET /api/v1/maintenance/` — List tickets (filtered)
- `POST /api/v1/maintenance/` — Create ticket
- `GET /api/v1/maintenance/{id}` — Get ticket
- `PUT /api/v1/maintenance/{id}` — Update ticket
- `POST /api/v1/maintenance/{id}/resolve` — Resolve ticket
- `DELETE /api/v1/maintenance/{id}` — Delete ticket

### Settings & Reports (6 routes) parimal
- `GET /api/v1/settings/` — Get system config
- `PUT /api/v1/settings/` — Update config (admin)
- `GET /api/v1/reports/admin/summary` — Admin dashboard (admin)
- `GET /api/v1/reports/gh/{id}/summary` — Manager dashboard
- `GET /api/v1/reports/gh/{id}/occupancy` — Occupancy report
- `GET /api/v1/reports/gh/{id}/maintenance` — Maintenance report

**Total: 36+ endpoints**

See [GHMS_Final_API_Reference.md](./GHMS_Final_API_Reference.md) for complete specification.

---

## Development Guide

### Adding a New Endpoint

1. **Define Pydantic Schema** (`app/schemas/schemas.py`)
   ```python
   class MyResourceCreateRequest(BaseModel):
       name: str
       description: Optional[str] = None
   
   class MyResourceResponse(BaseModel):
       id: UUID
       name: str
       created_at: datetime
   ```

2. **Add Database Model** (`app/models/models.py`)
   ```python
   class MyResource(Base):
       __tablename__ = "my_resources"
       id = Column(UUID, primary_key=True, default=uuid4)
       name = Column(String(255), nullable=False)
       created_at = Column(DateTime, default=datetime.utcnow)
   ```

3. **Create Router** (`app/routers/my_resource.py`)
   ```python
   from fastapi import APIRouter, Depends
   from app.dependencies import get_current_user
   
   router = APIRouter(prefix="/my-resources", tags=["My Resource"])
   
   @router.post("/", response_model=MyResourceResponse)
   async def create_resource(
       request: MyResourceCreateRequest,
       db: Session = Depends(get_db),
       current_user = Depends(get_current_user),
   ):
       # Implementation
       pass
   ```

4. **Include Router** (`app/main.py`)
   ```python
   from app.routers import my_resource_router
   app.include_router(my_resource_router, prefix=settings.API_V1_STR)
   ```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=app

# Run in watch mode
pytest-watch
```

### Database Migrations

```bash
# Create migration after model changes
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# View migration history
alembic history
```

### Debugging

```python
# Enable SQL logging
# In .env: SQLALCHEMY_ECHO=True

# Print query results
from sqlalchemy import text
result = db.execute(text("SELECT * FROM users WHERE id = :id"), {"id": user_id})
print(result.fetchall())

# Use Python debugger
import pdb; pdb.set_trace()
```

---

## Security Best Practices

### ✅ Implemented
- Bcrypt password hashing with 12 rounds
- JWT token-based authentication
- Role-based access control
- Environment-based configuration
- Input validation with Pe ydantic
- SQL injection protection (ORM)

### ⚠️ TODO / Production Checklist
- [ ] Implement rate limiting (slowapi)
- [ ] Add request/response logging
- [ ] Encrypt SMTP passwords (Fernet)
- [ ] Implement token blacklist for logout
- [ ] Add API key authentication option
- [ ] Enable HTTPS/TLS
- [ ] Setup CORS properly for production
- [ ] Add helmet/security headers
- [ ] Implement audit logging
- [ ] Setup database backups
- [ ] Use secrets manager (not .env in production)
- [ ] Enable database connection pooling
- [ ] Add health checks and monitoring
- [ ] Implement request/response limits

---

## Environment Variables

See `.env.example` for all available options.

**Critical for Production:**
```
DATABASE_URL=postgresql://...    (Strong credentials)
JWT_SECRET_KEY=...               (Generate random 32+ char string)
DEBUG=False                       (Never True in production)
ENVIRONMENT=production
CORS_ORIGINS=...                 (Your frontend domain only)
SMTP_PASSWORD=...                (Encrypted, not plaintext)
```

---

## Performance Optimization Opportunities

1. **Database**: Add indexes on frequently filtered columns
2. **Caching**: Redis for guest house/settings caching
3. **Background Jobs**: Celery for auto-expiration, email sending
4. **Async**: Make email sending truly async
5. **Query Optimization**: Use select-specific fields, eager loading
6. **Pagination**: Ensure all list endpoints use limit/offset
7. **Connection Pooling**: Already configured in database.py
8. **Compression**: Enable gzip compression in middleware

---

## Integration with Frontend

Frontend expects all API responses in this format:

```javascript
// Success response
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Room 101",
  "status": "available",
  "created_at": "2026-04-01T10:00:00Z"
}

// List response with pagination
{
  "total": 42,
  "page": 1,
  "limit": 20,
  "data": [...]
}

// Error response
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email format",
    "details": {}
  }
}
```

---

## Contributing

**See [CONTRIBUTING.md](./CONTRIBUTING.md) for detailed contribution guide with:**
- Development setup instructions
- Branch naming conventions
- Step-by-step endpoint implementation guide
- Code standards and best practices
- Testing requirements
- Git workflow and commit conventions
- Debugging and troubleshooting tips
- FAQ for common questions

**Quick checklist when adding new features:**
1. **Write tests first** (TDD approach)
2. **Add docstrings** to all functions
3. **Update README** with endpoint details
4. **Follow existing patterns** (routers, schemas, models)
5. **Validate input** with Pydantic
6. **Handle errors gracefully** with HTTP exceptions
7. **Add database migration** if model changes
8. **Update API_REFERENCE.md** if API changes

---

## Troubleshooting

### Database connection error
```
FATAL: role "ghms_user" does not exist
```
Solution: Create PostgreSQL user
```bash
psql -U postgres
CREATE USER ghms_user WITH PASSWORD 'ghms_password';
CREATE DATABASE ghms_db OWNER ghms_user;
GRANT ALL PRIVILEGES ON DATABASE ghms_db TO ghms_user;
```

### JWT token errors
```
Invalid or expired token
```
- Check if token was modified
- Verify JWT_SECRET_KEY hasn't changed
- Ensure token hasn't expired (check exp claim)

### CORS errors
```
Access to XMLHttpRequest blocked by CORS policy
```
- Verify frontend domain in CORS_ORIGINS
- Check for typos in URL
- Ensure Access-Control-Allow-* headers present

### Migration issues
```
Target database is not up to date
```
Solution: Run migrations
```bash
alembic upgrade head
```

---

## Next Steps

1. **Setup Database**: Create PostgreSQL database and run migrations
2. **Configure Settings**: Create `.env` from `.env.example`
3. **Test Authentication**: Use Swagger UI to test login endpoint
4. **Implement Services**: Flesh out business logic in services/ layer
5. **Add Tests**: Create test suite for endpoints
6. **Wire Frontend**: Connect React frontend toAPI endpoints
7. **Deploy**: Setup production environment with proper security

---

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Pydantic Validation](https://docs.pydantic.dev/)
- [PostgreSQL](https://www.postgresql.org/docs/)
- [JWT Best Practices](https://tools.ietf.org/html/rfc8949)
- [API Reference](./GHMS_Final_API_Reference.md)
- [Frontend Context](../Frontend/CONTEXT.md)

---

**Developed for Bharat Infra Corp — April 2026**
