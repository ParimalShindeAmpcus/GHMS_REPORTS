# Contributing to GHMS Backend

Welcome to the Guest House Management System backend! This guide will help you set up your development environment, understand the codebase structure, and contribute effectively.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Development Setup](#development-setup)
3. [Branch Strategy](#branch-strategy)
4. [Endpoint Implementation Guide](#endpoint-implementation-guide)
5. [Code Standards](#code-standards)
6. [Testing Requirements](#testing-requirements)
7. [Git Workflow](#git-workflow)
8. [Code Review Checklist](#code-review-checklist)
9. [Debugging & Troubleshooting](#debugging--troubleshooting)
10. [FAQ](#faq)

---

## Prerequisites

Before you start, ensure you have:

- **Python 3.9+** — `python --version`
- **PostgreSQL 12+** — `psql --version`
- **Git** — `git --version`
- **Code Editor** — VS Code recommended with extensions:
  - Python (Microsoft)
  - Pylance (Microsoft)
  - Prettier (Code formatter)
  - REST Client (for testing APIs)

---

## Development Setup

### 1. Clone the Repository

```bash
git clone <repo-url> GHMS
cd GHMS/Backend
```

### 2. Create Virtual Environment

```bash
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Optional Dev Tools:**
```bash
pip install pytest-watch    # Auto-run tests on file change
pip install black          # Code formatter
pip install flake8         # Linter
pip install mypy          # Type checker
```

### 4. Setup Database

```bash
# Create PostgreSQL database
createdb ghms_db

# Create database user (if not exists)
psql -U postgres
CREATE USER ghms_user WITH PASSWORD 'ghms_password';
GRANT ALL PRIVILEGES ON DATABASE ghms_db TO ghms_user;
\q

# Create .env file from template
cp .env.example .env

# Edit .env with your database credentials
# DATABASE_URL=postgresql://ghms_user:ghms_password@localhost:5432/ghms_db
```

### 5. Run Database Migrations

```bash
# Create initial migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations
alembic upgrade head

# Verify tables created
psql -U ghms_user -d ghms_db -c "\dt"
```

### 6. Start Development Server

```bash
# Terminal 1 - API Server
python main.py
# Should output: "Uvicorn running on http://127.0.0.1:8000"

# Terminal 2 (optional) - Watch tests
pytest-watch
```

### 7. Verify Setup

```bash
# Test API health check
curl http://localhost:8000/health

# Open Swagger UI documentation
# Visit: http://localhost:8000/docs
```

---

## Branch Strategy

### Branch Naming Convention

```
<developer-name>/<task-type>/<description>

Examples:
- rahul/feature/auth-login-endpoint
- rachna/feature/user-management
- gokul/feature/room-grid-endpoint
- hrutunjay/feature/maintenance-tickets
- parimal/feature/reports-dashboard
```

### Task Types

- `feature/` — New endpoint implementation
- `bugfix/` — Fix for existing code
- `refactor/` — Code restructuring
- `docs/` — Documentation updates
- `test/` — Test additions

### Creating a Branch

```bash
# Update main branch
git checkout main
git pull origin main

# Create new branch
git checkout -b rahul/feature/auth-login-endpoint

# Push branch to remote
git push -u origin rahul/feature/auth-login-endpoint
```

---

## Endpoint Implementation Guide

### High-Level Flow

```
1. Pick Task (assigned)
   ↓
2. Create Branch (branch-naming)
   ↓
3. Examine Skeleton Code (routers/*.py)
   ↓
4. Implement Business Logic
   ↓
5. Write Tests
   ↓
6. Run Tests Locally
   ↓
7. Commit with Conventional Messages
   ↓
8. Push & Open PR
   ↓
9. Address Review Feedback
   ↓
10. Merge to Main
```

### Step 1: Review Assigned Endpoints

Your assigned endpoints are:

#### Rahul (Authentication + Guest Houses)
**Auth Endpoints:**
- POST /api/v1/auth/login
- POST /api/v1/auth/logout
- POST /api/v1/auth/refresh
- GET /api/v1/auth/me

**Guest House Endpoints:**
- GET /api/v1/guest-houses/
- POST /api/v1/guest-houses/
- GET /api/v1/guest-houses/{id}
- PUT /api/v1/guest-houses/{id}
- DELETE /api/v1/guest-houses/{id}

**Implementation Start Guide:**
1. Open [app/routers/auth.py](./app/routers/auth.py)
2. Look for `@router.post("/login")` decorator
3. Find `# TODO:` comments showing what to implement
4. Reference [app/utils/security.py](./app/utils/security.py) for password verification
5. Check [IMPLEMENTATION_CHECKLIST.md](./IMPLEMENTATION_CHECKLIST.md#-authentication-implementation)

---

#### Rachna (Users + Bookings)
**User Management Endpoints:**
- GET /api/v1/users/
- POST /api/v1/users/
- GET /api/v1/users/{id}
- PUT /api/v1/users/{id}
- DELETE /api/v1/users/{id}

**Booking Endpoints:**
- GET /api/v1/bookings/
- POST /api/v1/bookings/
- GET /api/v1/bookings/{id}
- PUT /api/v1/bookings/{id}/status
- DELETE /api/v1/bookings/{id}

**Implementation Start Guide:**
1. Open [app/routers/users.py](./app/routers/users.py) for user management
2. Open [app/routers/bookings.py](./app/routers/bookings.py) for bookings
3. Review state machine logic in docstrings
4. Check [IMPLEMENTATION_CHECKLIST.md](./IMPLEMENTATION_CHECKLIST.md#-users-implementation)
5. **Critical**: Implement booking state machine carefully (pending → confirmed → checked_in → completed)

---

#### Gokul (Rooms)
**Room Endpoints:**
- GET /api/v1/rooms/
- POST /api/v1/rooms/
- GET /api/v1/rooms/{id}
- PUT /api/v1/rooms/{id}
- DELETE /api/v1/rooms/{id}
- GET /api/v1/rooms/grid
- GET /api/v1/rooms/availability

**Room Section Endpoints:**
- POST /api/v1/room-sections/
- PATCH /api/v1/room-sections/{id}
- DELETE /api/v1/room-sections/{id}

**Implementation Start Guide:**
1. Open [app/routers/rooms.py](./app/routers/rooms.py)
2. Understand Room ↔ RoomSection relationship in [app/models/models.py](./app/models/models.py)
3. Review grid endpoint requirements
4. Check availability date range logic
5. See [IMPLEMENTATION_CHECKLIST.md](./IMPLEMENTATION_CHECKLIST.md#-rooms-implementation)

---

#### Hrutunjay (Maintenance)
**Maintenance Ticket Endpoints:**
- GET /api/v1/maintenance/
- POST /api/v1/maintenance/
- GET /api/v1/maintenance/{id}
- PUT /api/v1/maintenance/{id}
- POST /api/v1/maintenance/{id}/resolve
- DELETE /api/v1/maintenance/{id}

**Implementation Start Guide:**
1. Open [app/routers/maintenance.py](./app/routers/maintenance.py)
2. Understand MaintenanceTicket model in models.py
3. Review section status blocking logic
4. Resolution time calculation logic
5. See [IMPLEMENTATION_CHECKLIST.md](./IMPLEMENTATION_CHECKLIST.md#-maintenance-implementation)

---

#### Parimal (Settings & Reports)
**Settings Endpoints:**
- GET /api/v1/settings/
- PUT /api/v1/settings/

**Report Endpoints:**
- GET /api/v1/reports/admin/summary
- GET /api/v1/reports/gh/{id}/summary
- GET /api/v1/reports/gh/{id}/occupancy
- GET /api/v1/reports/gh/{id}/maintenance

**Implementation Start Guide:**
1. Open [app/routers/settings_reports.py](./app/routers/settings_reports.py)
2. Understand Settings singleton pattern
3. Learn KPI calculation logic
4. Review date range filtering for reports
5. See [IMPLEMENTATION_CHECKLIST.md](./IMPLEMENTATION_CHECKLIST.md#-️-settings-implementation)

---

### Step 2: Understand the Skeleton Code

**Example: POST /api/v1/auth/login**

```python
@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
) -> TokenResponse:
    """
    Authenticate user with email and password.
    
    This endpoint is the main entry point for user authentication.
    
    Args:
        request (LoginRequest): Contains `email` and `password` fields
        db (Session): Database session (auto-injected)
    
    Returns:
        TokenResponse: Contains `access_token`, `refresh_token`, `expires_in`
    
    Raises:
        HTTPException(401): Invalid email/password combination
        HTTPException(403): User account is inactive
    
    Examples:
        ```python
        curl -X POST http://localhost:8000/api/v1/auth/login \\
          -H "Content-Type: application/json" \\
          -d '{"email": "manager@company.com", "password": "SecurePass123"}'
        
        # Response:
        {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "expires_in": 28800
        }
        ```
    """
    # TODO: Query user by email (case-insensitive)
    # user = db.query(User).filter(User.email == request.email).first()
    
    # TODO: Check if user exists
    # if not user: raise HTTPException(401, "Invalid credentials")
    
    # TODO: Verify password
    # if not verify_password(request.password, user.password_hash):
    #     raise HTTPException(401, "Invalid credentials")
    
    # TODO: Check user status is active
    # if user.status != "active":
    #     raise HTTPException(403, "User inactive")
    
    # TODO: Generate JWT tokens
    # access_token = create_access_token(...)
    # refresh_token = create_refresh_token(...)
    
    # TODO: Return token response
    # return TokenResponse(...)
    pass
```

### Step 3: Implement the Logic

**Replace the TODO comments:**

```python
@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
) -> TokenResponse:
    """..."""
    
    # Query user by email (case-insensitive)
    user = db.query(User).filter(
        User.email == request.email.lower()
    ).first()
    
    # Check if user exists
    if not user:
        logger.warning(f"Login attempt with non-existent email: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not verify_password(request.password, user.password_hash):
        logger.warning(f"Login attempt with wrong password for email: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check user status
    if user.status != UserStatus.ACTIVE:
        logger.warning(f"Login attempt for inactive user: {request.email}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Generate JWT tokens
    access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        role=user.role.value
    )
    refresh_token = create_refresh_token(
        user_id=str(user.id)
    )
    
    # Return response
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=28800  # 8 hours in seconds
    )
```

### Step 4: Write Tests

Create [tests/test_auth.py](./tests/test_auth.py):

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.models import User, UserRole, UserStatus
from app.utils.security import hash_password

client = TestClient(app)

@pytest.fixture
def db_user(db):
    """Create test user."""
    user = User(
        email="test@company.com",
        password_hash=hash_password("TestPassword123"),
        name="Test Manager",
        emp_id="EMP001",
        role=UserRole.MANAGER,
        status=UserStatus.ACTIVE
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def test_login_success(db_user):
    """Test successful login."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "test@company.com", "password": "TestPassword123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()

def test_login_invalid_email():
    """Test login with non-existent email."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@company.com", "password": "Password123"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"

def test_login_invalid_password(db_user):
    """Test login with wrong password."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "test@company.com", "password": "WrongPassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"

def test_login_inactive_user(db):
    """Test login with inactive user."""
    user = User(
        email="inactive@company.com",
        password_hash=hash_password("TestPassword123"),
        name="Inactive Manager",
        emp_id="EMP002",
        role=UserRole.MANAGER,
        status=UserStatus.INACTIVE
    )
    db.add(user)
    db.commit()
    
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@company.com", "password": "TestPassword123"}
    )
    assert response.status_code == 403
    assert "inactive" in response.json()["detail"].lower()
```

### Step 5: Run Tests

```bash
# Run specific test file
pytest tests/test_auth.py -v

# Run single test
pytest tests/test_auth.py::test_login_success -v

# Run with coverage
pytest tests/test_auth.py --cov=app.routers.auth

# Watch mode (auto-run on file change)
pytest-watch tests/test_auth.py
```

---

## Code Standards

### 1. Python Code Style (PEP 8)

```python
# ✅ Good
def create_user_account(
    email: str,
    password: str,
    name: str,
    db: Session = Depends(get_db)
) -> UserResponse:
    """Create new user account with validation."""
    pass

# ❌ Bad
def createUserAccount(email,password,name,db):
    pass
```

### 2. Type Hints (Required)

```python
# ✅ Good
def verify_credentials(
    email: str,
    password: str
) -> bool:
    """Verify email and password combination."""
    return True

# ❌ Bad
def verify_credentials(email, password):
    return True
```

### 3. Docstrings (Google Style)

```python
# ✅ Good
def create_access_token(
    user_id: UUID,
    role: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Generate JWT access token for user.
    
    Args:
        user_id (UUID): User's unique identifier
        role (str): User's role (admin, manager)
        expires_delta (Optional[timedelta]): Token expiration time
    
    Returns:
        str: Encoded JWT token
    
    Raises:
        ValueError: If user_id is invalid
    
    Examples:
        ```python
        token = create_access_token(user.id, "manager")
        print(token)  # eyJhbGc...
        ```
    """
    pass

# ❌ Bad
def create_access_token(user_id, role, expires_delta=None):
    # Make token
    return token
```

### 4. Imports Organization

```python
# ✅ Good (organized by group)
import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.models import User
from app.schemas import UserCreateRequest
from app.utils.security import hash_password

# ❌ Bad (mixed order)
from app.utils.security import hash_password
import logging
from app.models import User
from datetime import datetime
```

### 5. Constants

```python
# ✅ Good
TOKEN_EXPIRE_HOURS = 8
BCRYPT_ROUNDS = 12
MAX_LOGIN_ATTEMPTS = 5
PASSWORD_MIN_LENGTH = 8

# ❌ Bad
token_expire_hours = 8
EXPIRE_TIME = 28800  # What does this mean?
```

### 6. Error Handling

```python
# ✅ Good
try:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        logger.warning(f"User not found: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
except SQLAlchemyError as e:
    logger.error(f"Database error: {str(e)}")
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Database error occurred"
    )

# ❌ Bad
user = db.query(User).filter(User.id == user_id).first()
if not user:
    return {"error": "Not found"}  # Wrong status code
```

### 7. Logger Usage

```python
import logging

logger = logging.getLogger(__name__)

# ✅ Good
logger.info(f"User login successful: {user.email}")
logger.warning(f"Failed login attempt for email: {email}")
logger.error(f"Database connection failed: {str(error)}")

# ❌ Bad
print("User login")  # Never use print
logger.debug(f"User: {user.password_hash}")  # Never log sensitive data
```

---

## Testing Requirements

### Test Coverage

Each endpoint **must** have:

- ✅ **Happy path test** — Normal successful operation
- ✅ **Error cases** — 404, 401, 403, 409, etc.
- ✅ **Input validation** — Invalid data handling
- ✅ **Authorization tests** — Role-based access control
- ✅ **Edge cases** — Boundary conditions

### Test File Structure

```
tests/
├── conftest.py              # Shared fixtures
├── test_auth.py             # Auth endpoints
├── test_users.py            # User management
├── test_guest_houses.py     # Guest houses
├── test_rooms.py            # Rooms and sections
├── test_bookings.py         # Bookings (critical!)
├── test_maintenance.py      # Maintenance tickets
└── test_reports.py          # Reports and settings
```

### Example Test File (conftest.py)

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db
from app.models import User, UserRole, UserStatus
from app.utils.security import hash_password

# In-memory SQLite for testing
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)

@pytest.fixture
def db():
    """Create test database session."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def test_admin_user(db):
    """Create test admin user."""
    user = User(
        email="admin@company.com",
        password_hash=hash_password("AdminPassword123"),
        name="Test Admin",
        emp_id="ADMIN001",
        role=UserRole.ADMIN,
        status=UserStatus.ACTIVE
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@pytest.fixture
def test_manager_user(db):
    """Create test manager user."""
    user = User(
        email="manager@company.com",
        password_hash=hash_password("ManagerPassword123"),
        name="Test Manager",
        emp_id="MGR001",
        role=UserRole.MANAGER,
        status=UserStatus.ACTIVE
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@pytest.fixture
def admin_token(client, test_admin_user):
    """Get JWT token for admin user."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@company.com", "password": "AdminPassword123"}
    )
    return response.json()["access_token"]

@pytest.fixture
def manager_token(client, test_manager_user):
    """Get JWT token for manager user."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "manager@company.com", "password": "ManagerPassword123"}
    )
    return response.json()["access_token"]
```

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py

# Run specific test
pytest tests/test_auth.py::test_login_success

# Run with coverage report
pytest --cov=app --cov-report=html

# Run in watch mode (auto-run on change)
pytest-watch

# Stop at first failure
pytest -x

# Show print statements
pytest -s
```

---

## Git Workflow

### 1. Commit Message Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat:` — New feature (endpoint)
- `fix:` — Bug fix
- `refactor:` — Code restructuring
- `test:` — Test additions
- `docs:` — Documentation
- `style:` — Code style (formatting, not functionality)
- `perf:` — Performance improvements

**Examples:**

```bash
# Good commits
git commit -m "feat(auth): implement login endpoint with JWT token generation"
git commit -m "test(auth): add test cases for login with invalid credentials"
git commit -m "fix(bookings): correct section status update in booking confirmation"
git commit -m "docs(readme): update installation instructions"
git commit -m "refactor(models): extract common timestamp fields to mixin"

# Bad commits
git commit -m "fixed stuff"
git commit -m "WIP"
git commit -m "as per feedback"
```

### 2. Creating a Pull Request

```bash
# 1. Push your branch
git push origin rahul/feature/auth-login-endpoint

# 2. Go to GitHub and create PR
# Title: feat(auth): Implement login endpoint
# Description: 
#   - Implement POST /api/v1/auth/login endpoint
#   - Verify user credentials against bcrypt hash
#   - Generate JWT access and refresh tokens
#   - Add comprehensive test coverage
#   - Fixes Bug #C2 (plaintext passwords)
#
# Checklist:
#   - [x] Tests passing locally
#   - [x] All TODOs implemented
#   - [x] Docstrings added
#   - [x] Schema matches API reference
```

### 3. Code Review Process

```
Developer → Opens PR → Reviewers → Approve/Request Changes → Merge
```

**Typical review takes:** 24-48 hours

---

## Code Review Checklist

**Before opening a PR, ensure:**

- [ ] **Functionality**
  - [ ] Endpoint works as specified in API_REFERENCE.md
  - [ ] All TODO comments replaced with actual code
  - [ ] Database queries are correct
  - [ ] Response format matches schema

- [ ] **Code Quality**
  - [ ] PEP 8 compliance (`flake8 app/routers/your_router.py`)
  - [ ] Type hints on all functions
  - [ ] Proper error handling (no bare `except`)
  - [ ] No hardcoded values/secrets

- [ ] **Testing**
  - [ ] All tests passing (`pytest -v`)
  - [ ] Test coverage >80% for new code
  - [ ] Happy path test exists
  - [ ] Error cases covered
  - [ ] Authorization tests included

- [ ] **Documentation**
  - [ ] Function docstrings complete (Args, Returns, Raises, Examples)
  - [ ] API endpoint docstring updated
  - [ ] Complex logic commented
  - [ ] Sensitive operations logged

- [ ] **Database**
  - [ ] No N+1 queries (use eager loading if needed)
  - [ ] Proper foreign key constraints
  - [ ] Migration created if schema changed
  - [ ] Indexes added for frequently searched fields

- [ ] **Security**
  - [ ] Input validation (Pydantic schemas)
  - [ ] Authorization checks (role-based)
  - [ ] No SQL injection (using ORM)
  - [ ] Sensitive data not logged
  - [ ] Passwords hashed (never plaintext)

---

## Debugging & Troubleshooting

### 1. Database Connection Issues

**Error:** `FATAL: role "ghms_user" does not exist`

**Solution:**
```bash
# Connect as postgres user
psql -U postgres

# Create user and database
CREATE USER ghms_user WITH PASSWORD 'ghms_password';
CREATE DATABASE ghms_db OWNER ghms_user;
GRANT ALL PRIVILEGES ON DATABASE ghms_db TO ghms_user;

\q
```

### 2. JWT Token Errors

**Error:** `Invalid or expired token`

**Debug:**
```python
# Add to your endpoint temporarily
import jwt

try:
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    print(f"Token valid: {payload}")
except jwt.ExpiredSignatureError:
    print("Token expired")
except jwt.InvalidTokenError as e:
    print(f"Invalid token: {str(e)}")
```

### 3. Test Failures

**Error:** `AssertionError: assert 404 == 200`

**Debug:**
```python
# Add debug output to test
def test_create_guest_house():
    response = client.post(
        "/api/v1/guest-houses/",
        json={"name": "Villa X", "city": "Mumbai"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")  # See actual error
    assert response.status_code == 201
```

### 4. Slow Queries

**Issue:** Endpoint taking >1 second

**Debug:**
```bash
# Enable SQL query logging in .env
SQLALCHEMY_ECHO=True

# Run endpoint and check logs
python main.py

# Check for N+1 queries
# Solution: Use joinedload() for relationships
from sqlalchemy.orm import joinedload

bookings = db.query(Booking).options(
    joinedload(Booking.guest)
).all()
```

### 5. CORS Errors

**Error:** `Access to XMLHttpRequest blocked by CORS policy`

**Solution:**
```python
# Check CORS_ORIGINS in .env
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]

# Verify in app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## FAQ

### Q: How do I find TODO items I need to implement?

**A:** Search for TODO comments in your assigned router:

```bash
grep -n "TODO" app/routers/your_router.py
```

### Q: Where do I find example queries?

**A:** Check [IMPLEMENTATION_CHECKLIST.md](./IMPLEMENTATION_CHECKLIST.md) for each endpoint, which includes:
- Example code snippets
- Common queries
- Error handling patterns

### Q: How do I handle complex business logic?

**A:** 
1. Write logic in the router (for now)
2. Later, extract to `app/services/` directory
3. Keep routers thin (just receive/return)

```python
# Bad - Too much logic in router
@router.post("/bookings/")
async def create_booking(request: BookingCreateRequest, db: Session = Depends(get_db)):
    # 50 lines of business logic here
    pass

# Good - Extract to service
# In app/services/booking_service.py
def create_booking(request: BookingCreateRequest, db: Session):
    # All logic here
    pass

# In router
@router.post("/bookings/")
async def create_booking(request: BookingCreateRequest, db: Session = Depends(get_db)):
    return create_booking(request, db)  # Delegate to service
```

### Q: How do I test an endpoint with authentication?

**A:** Use the fixture token in conftest.py:

```python
def test_list_users(client, admin_token):
    """Admin can see all users."""
    response = client.get(
        "/api/v1/users/",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200

def test_list_users_unauthorized(client):
    """Unauthenticated request fails."""
    response = client.get("/api/v1/users/")
    assert response.status_code == 401
```

### Q: Can I modify the database models?

**A:** Yes, but:
1. Create a migration: `alembic revision --autogenerate -m "Description"`
2. Apply it: `alembic upgrade head`
3. Update docstrings in models.py
4. Update related schemas in schemas.py
5. Update tests

### Q: How do I add a new dependency/library?

**A:**
```bash
# Install package
pip install new_package

# Update requirements.txt
pip freeze > requirements.txt

# Commit changes
git add requirements.txt
git commit -m "chore: add new_package dependency"
```

### Q: What if I discover a bug in the skeleton code?

**A:** 
1. Create a bug fix branch: `git checkout -b <yourname>/bugfix/description`
2. Fix the bug
3. Write tests
4. Open PR with "bugfix:" prefix
5. Ping the team in PR description

### Q: How do I handle validation errors?

**A:** Pydantic handles most automatically:

```python
# Pydantic validates this automatically
class LoginRequest(BaseModel):
    email: EmailStr  # Invalid email raises 422
    password: str = Field(min_length=8)  # Too short raises 422

# Custom validation
class BookingCreateRequest(BaseModel):
    checkin: datetime
    checkout: datetime
    
    @field_validator('checkout')
    @classmethod
    def checkout_after_checkin(cls, v, info):
        if 'checkin' in info.data and v <= info.data['checkin']:
            raise ValueError('checkout must be after checkin')
        return v
```

### Q: What metrics should I track?

**A:** For reporting/dashboards:
- Endpoint response time
- Database query count
- Test coverage
- Error rate

---

## Development Workflow Summary

```
1. git pull origin main                          # Get latest
2. git checkout -b RAJ/feature/description       # Create branch
3. Make code changes                             # Implement
4. pytest tests/test_your_changes.py             # Test locally
5. git add .                                     # Stage changes
6. git commit -m "feat(scope): description"      # Commit
7. git push origin RAJ/feature/description       # Push
8. Open PR on GitHub                            # Submit
9. Address review feedback                       # Iterate
10. Squash & merge to main                       # Close
```

---

## 📞 Getting Help

- **Questions?** Ask in #backend Slack channel
- **Stuck?** Schedule 15-min pair programming session
- **Bug found?** Create GitHub issue with details
- **Need review?** Tag reviewers in PR

---

## Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Tutorial](https://docs.sqlalchemy.org/)
- [Pydantic Validation](https://docs.pydantic.dev/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [API Reference](./GHMS_Final_API_Reference.md)
- [Implementation Checklist](./IMPLEMENTATION_CHECKLIST.md)

---

**Last Updated:** April 7, 2026  
**Version:** 1.0  
**Team:** Rahul, Rachna, Gokul, Hrutunjay, Parimal
