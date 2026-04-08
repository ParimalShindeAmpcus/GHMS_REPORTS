# GHMS Backend Configuration

"""
Environment and application configuration module.

This module handles all configuration settings for the FastAPI application,
including database, authentication, email, and logging settings.

Settings are loaded from environment variables with sensible defaults.
Follows Pydantic Settings pattern for validation and type safety.
"""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Attributes:
        APP_NAME (str): Application name
        DEBUG (bool): Debug mode flag
        DATABASE_URL (str): PostgreSQL database connection URL
        SQLALCHEMY_ECHO (bool): Log all SQL statements
        JWT_SECRET_KEY (str): Secret key for JWT signing
        JWT_ALGORITHM (str): Algorithm for JWT encoding
        JWT_EXPIRATION_HOURS (int): Access token expiration time in hours
        JWT_REFRESH_EXPIRATION_DAYS (int): Refresh token expiration time in days
        SMTP_HOST (str): SMTP server hostname
        SMTP_PORT (int): SMTP server port
        SMTP_USER (str): SMTP authentication username
        SMTP_PASSWORD (str): SMTP authentication password
        SMTP_FROM_EMAIL (str): Sender email address
        BOOKING_EXPIRY_HOURS (int): Hours before pending booking auto-rejection
        API_V1_STR (str): API version prefix
        CORS_ORIGINS (list): Allowed CORS origins
    """
    
    # Application Settings
    APP_NAME: str = "GHMS - Guest House Management System"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"  # development, staging, production
    
    # Database Configuration
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/ghms_db"
    SQLALCHEMY_ECHO: bool = True  # Set to False in production
    
    # JWT Configuration - CRITICAL: Change SECRET_KEY in production!
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production-min-32-chars-required"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 8
    JWT_REFRESH_EXPIRATION_DAYS: int = 7
    
    # Development Settings
    SKIP_DB_INIT: bool = True  # Skip DB init on startup (for dev without PostgreSQL)
    
    # SMTP Configuration
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = "noreply@bharatinfra.com"
    SMTP_USE_TLS: bool = True
    
    # Business Logic Configuration
    BOOKING_EXPIRY_HOURS: int = 24
    CHECKIN_TIME: str = "14:00"
    CHECKOUT_TIME: str = "11:00"
    CLEANING_BUFFER_MINUTES: int = 30
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    
    # CORS Configuration
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8080",  # Vite dev server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8080",
    ]
    
    # Pagination Defaults
    DEFAULT_PAGE_LIMIT: int = 20
    MAX_PAGE_LIMIT: int = 100
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60
    
    class Config:
        """Pydantic config for settings file loading."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings.
    
    Uses LRU cache to avoid re-loading settings from environment on each call.
    This is a dependency that can be injected into FastAPI routes.
    
    Returns:
        Settings: Configured settings instance
        
    Example:
        ```python
        from app.config.settings import get_settings
        
        def my_route(settings: Settings = Depends(get_settings)):
            return {"debug": settings.DEBUG}
        ```
    """
    return Settings()
