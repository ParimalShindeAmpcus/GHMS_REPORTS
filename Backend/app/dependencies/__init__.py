"""FastAPI dependency injection helpers."""

from .auth import (
    get_current_user,
    require_admin,
    require_manager,
    get_current_admin_user,
    get_current_manager_user,
    Manager,
)

__all__ = [
    "get_current_user",
    "require_admin",
    "require_manager",
    "get_current_admin_user",
    "get_current_manager_user",
    "Manager",
]
