"""
Team Model
~~~~~~~~~~

Represents a research team that can own projects.

This is a plain Python class (not a SQLAlchemy model). Data is persisted
via :class:`~molecular.app.services.storage_service.StorageService`.
"""

import uuid
from datetime import datetime, timezone


class Team:
    """A research team with shared projects."""

    ENTITY_TYPE = "teams"

    def __init__(self, **kwargs):
        self.id = kwargs.get("id", str(uuid.uuid4()))
        self.name = kwargs.get("name", "")
        self.description = kwargs.get("description", "")
        self.created_at = kwargs.get(
            "created_at", datetime.now(timezone.utc).isoformat()
        )
        self.owner_id = kwargs.get("owner_id")
        self.member_ids = kwargs.get("member_ids", [])

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "owner_id": self.owner_id,
            "member_ids": self.member_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Team":
        return cls(**data)

    def __repr__(self) -> str:
        return f"<Team {self.name!r}>"
