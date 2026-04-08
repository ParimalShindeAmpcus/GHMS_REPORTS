"""API routers collection."""

from .auth import router as auth_router
from .users import router as users_router
from .guest_houses import router as guest_houses_router
from .rooms import router as rooms_router
from .bookings import router as bookings_router
from .maintenance import router as maintenance_router
from .settings_reports import router as settings_reports_router

__all__ = [
    "auth_router",
    "users_router",
    "guest_houses_router",
    "rooms_router",
    "bookings_router",
    "maintenance_router",
    "settings_reports_router",
]
