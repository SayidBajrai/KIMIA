"""
User Model
~~~~~~~~~~

Represents a registered user with authentication and role-based access control.

This is a plain Python class (not a SQLAlchemy model). Data is persisted
via :class:`~molecular.app.services.storage_service.StorageService`.
"""

import uuid
from datetime import datetime, timezone
from werkzeug.security import check_password_hash, generate_password_hash


class User:
    """A platform user with login credentials and roles."""

    ENTITY_TYPE = "users"
    ROLES = ("admin", "editor", "viewer")

    def __init__(self, **kwargs):
        self.id = kwargs.get("id", str(uuid.uuid4()))
        self.email = kwargs.get("email", "")
        self.username = kwargs.get("username", "")
        self.password_hash = kwargs.get("password_hash", "")
        self.role = kwargs.get("role", "editor")
        self.is_active = kwargs.get("is_active", True)
        self.is_admin = kwargs.get("is_admin", False)
        self.api_token = kwargs.get("api_token")
        self.created_at = kwargs.get(
            "created_at", datetime.now(timezone.utc).isoformat()
        )
        self.last_login = kwargs.get("last_login")

    def set_password(self, password: str) -> None:
        """Hash and store the password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verify a password against the stored hash."""
        return check_password_hash(self.password_hash, password)

    def has_role(self, *roles: str) -> bool:
        """Check if user has any of the given roles."""
        return self.role in roles

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def get_id(self) -> str:
        return self.id

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "password_hash": self.password_hash,
            "role": self.role,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "api_token": self.api_token,
            "created_at": self.created_at,
            "last_login": self.last_login,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(**data)

    def __repr__(self) -> str:
        return f"<User {self.username!r} [{self.role}]>"
