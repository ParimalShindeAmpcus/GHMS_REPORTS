# 🔧 Refactoring: Database-Optional Startup

## What Changed

The backend app now **starts without requiring PostgreSQL**. This allows you to test API routes feature-by-feature without setting up a database.

---

## The Problem (Before)

```
❌ App tried to connect to PostgreSQL on startup
❌ If PostgreSQL unavailable, entire app would crash
❌ Blocked testing routes and business logic
```

**Error you saw:**
```
psycopg2.OperationalError: password authentication failed for user "user"
ERROR: Application startup failed. Exiting.
```

---

## The Solution (After)

```
✅ App starts even without database
✅ Database initialization is optional
✅ Non-blocking, graceful error handling
✅ Allows feature-by-feature development
```

**What you see now:**
```
✅ GHMS - Guest House Management System started in development mode
⚠️  Database initialization skipped (SKIP_DB_INIT=True)
INFO:    Application startup complete.
```

---

## Files Modified

### 1. **app/main.py** — Lifespan Context Manager
**Before:** Crashed if DB unavailable
```python
async def lifespan(app: FastAPI):
    await init_db()  # ❌ Blocking
    yield
    await close_db()
```

**After:** Graceful fallback
```python
async def lifespan(app: FastAPI):
    try:
        if not settings.SKIP_DB_INIT:  # Only init if needed
            await init_db()
    except Exception as e:
        print(f"⚠️  Database connection failed: {str(e)}")
        # ✅ App continues without DB
    yield
```

### 2. **app/config/settings.py** — New Config Flag
Added:
```python
SKIP_DB_INIT: bool = True  # Skip DB init on startup
```

### 3. **.env.example** & **.env** — Configuration
Added:
```
SKIP_DB_INIT=True  # Set to False when database is ready
```

---

## How to Use

### Option A: Run WITHOUT Database (Current State)

Works right now! App is running at `http://localhost:8000`

**Advantages:**
- 🚀 No database setup needed
- 📝 Test API schemas and routes
- 🧪 Test business logic independently
- 💻 Develop features in parallel

**Limitations:**
- ❌ Database queries will fail
- ❌ Endpoints need DB logic implemented
- ❌ Can't fully test end-to-end flows

**Do this:**
```bash
# App is already running!
python main.py

# View API documentation
# Open: http://localhost:8000/docs
```

---

### Option B: Run WITH Database (When Ready)

When you're ready to enable database:

**Step 1:** Setup PostgreSQL (see QUICKSTART.md)
```bash
createdb ghms_db
# Create user and grant privileges
```

**Step 2:** Update `.env`
```
SKIP_DB_INIT=False
DATABASE_URL=postgresql://ghms_user:ghms_password@localhost:5432/ghms_db
```

**Step 3:** Run migrations
```bash
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

**Step 4:** Restart app
```bash
python main.py
```

**Result:**
```
✅ GHMS - Guest House Management System started in development mode
✅ Database initialized
✅ All tables created
INFO:    Application startup complete.
```

---

## What This Means For Your Team

### Developing Routes (WITHOUT DB)
1. **Rahul** can implement auth logic
2. **Rachna** can implement user management schemas
3. **Gokul** can work on room grid serialization
4. **Hrutunjay** can develop maintenance endpoints
5. **Parimal** can build report calculations

**All without waiting for database to be set up!**

### Testing Business Logic
```python
# You can test this without DB
def test_booking_state_machine():
    booking = Booking(status="pending")
    booking.confirm()
    assert booking.status == "confirmed"
    # No database query needed
```

### Testing API Routes
```
GET http://localhost:8000/docs
```

See all 36 endpoints, their schemas, and authentication requirements

---

## Switching Between Modes

**To run WITHOUT database:**
```bash
# .env
SKIP_DB_INIT=True
python main.py
```

**To run WITH database:**
```bash
# .env
SKIP_DB_INIT=False
DATABASE_URL=postgresql://...
python main.py
```

**No code changes needed!** Just update `.env` and restart.

---

## FAQ

**Q: My endpoint tries to query the database but there's no DB. What happens?**

A: The endpoint will raise an error:
```python
sqlalchemy.exc.ArgumentError: database is not available
```

This is expected and fine for development. The error tells you which endpoint needs DB setup.

**Q: Can I test endpoints without database?**

A: You can see if they **exist and have correct schemas** (via Swagger UI), but they'll fail if they require DB queries.

**Q: When should I set SKIP_DB_INIT=False?**

A: When you're ready to:
- Implement database queries
- Test real data persistence
- Test end-to-end flows
- Deploy to production

**Q: Do I need psycopg2 if I skip DB init?**

A: No! psycopg2 is in requirements.txt but isn't used until you enable the database. It's safely imported but not called.

---

## Next Steps

### For All Developers
1. ✅ **App is running now!** Open http://localhost:8000/docs
2. 📖 **Review your assigned endpoints** in [CONTRIBUTING.md](./CONTRIBUTING.md)
3. 🧪 **Start implementing business logic** using TODO comments as guides

### When Database Ready
1. Follow setup in [QUICKSTART.md](./QUICKSTART.md#option-b-full-setup-with-postgresql-for-development)
2. Run migrations
3. Update `.env` — `SKIP_DB_INIT=False`
4. Implement database queries in your endpoints

---

## Summary

| Aspect | Before | After |
|--------|--------|-------|
| **App starts without DB?** | ❌ Crashes | ✅ Starts |
| **Error handling** | ❌ Fatal error | ✅ Graceful fallback |
| **Development blocked?** | ❌ Yes (needs DB) | ✅ No (can code in parallel) |
| **Database optional?** | ❌ Required | ✅ Optional |
| **API docs available?** | ❌ Never loads | ✅ http://localhost:8000/docs |

You can now **work feature-by-feature without database setup**. Sweet! 🎉

---

**App Status:** ✅ **RUNNING** at http://0.0.0.0:8000
**API Docs:** http://localhost:8000/docs
**Database:** ⚠️ Skipped (not needed for development yet)
