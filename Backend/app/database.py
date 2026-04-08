# GHMS Database Configuration

"""
Database connection and session management.

This module provides:
- SQLAlchemy engine and session configuration
- Database session dependency for FastAPI
- Abstract Base for all ORM models
- Database lifecycle utilities

All database operations should use the SessionLocal dependency injection
for automatic session management and transaction handling.
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import NullPool, QueuePool
from typing import Generator

from app.config.settings import get_settings

settings = get_settings()


def get_engine():
    """
    Create and configure SQLAlchemy engine.
    
    Configuration varies by environment:
    - Development: QueuePool with echo=True for SQL logging
    - Production: NullPool to avoid connection exhaustion
    
    Returns:
        Engine: Configured SQLAlchemy engine
        
    Note:
        In production, consider using pgBouncer for connection pooling
        instead of relying on SQLAlchemy's built-in pooling.
    """
    kwargs = {
        "echo": settings.SQLALCHEMY_ECHO,
        "future": True,
    }
    
    # Use NullPool in production to avoid connection exhaustion
    if settings.ENVIRONMENT == "production":
        kwargs["poolclass"] = NullPool
    else:
        kwargs["poolclass"] = QueuePool
        kwargs["pool_pre_ping"] = True  # Test connections before use
        kwargs["pool_recycle"] = 3600   # Recycle connections after 1 hour
    
    return create_engine(settings.DATABASE_URL, **kwargs)


# Create engine and session factory
engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI route handlers.
    
    Provides automatic session creation, cleanup, and error handling.
    
    Yields:
        Session: SQLAlchemy database session
        
    Raises:
        Exception: Re-raised after session rollback on error
        
    Usage in routes:
        ```python
        from fastapi import Depends
        from sqlalchemy.orm import Session
        from app.database import get_db
        
        @router.get("/items/")
        def list_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
        ```
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


async def init_db():
    """
    Initialize database tables.
    
    Creates all tables defined in Base.metadata.
    Should be called on application startup.
    
    In production, use Alembic migrations instead of direct table creation.
    See: alembic/env.py
    
    Warning:
        This is a development utility. Use Alembic for production migrations.
    """
    Base.metadata.create_all(bind=engine)


async def close_db():
    """
    Close database connections.
    
    Should be called on application shutdown.
    Disposes of all connection pool connections.
    """
    engine.dispose()
