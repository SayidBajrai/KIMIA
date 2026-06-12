"""
Project Model
~~~~~~~~~~~~~

A *Project* is the top-level organisational unit in Molecular.  Each
project contains proteins, experiments, datasets and molecular files.

This is a plain Python class (not a SQLAlchemy model). Data is persisted
via :class:`~molecular.app.services.storage_service.StorageService`.
"""

import uuid
from datetime import datetime, timezone


class Project:
    """A research project that groups related proteins and experiments."""

    ENTITY_TYPE = "projects"

    def __init__(self, **kwargs):
        self.id = kwargs.get("id", str(uuid.uuid4()))
        self.name = kwargs.get("name", "")
        self.description = kwargs.get("description", "")
        self.created_at = kwargs.get(
            "created_at", datetime.now(timezone.utc).isoformat()
        )
        self.updated_at = kwargs.get(
            "updated_at", datetime.now(timezone.utc).isoformat()
        )
        self.archived = kwargs.get("archived", False)
        self.owner_id = kwargs.get("owner_id")
        self.team_id = kwargs.get("team_id")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "archived": self.archived,
            "owner_id": self.owner_id,
            "team_id": self.team_id,
            "protein_count": 0,
            "experiment_count": 0,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(**data)

    def __repr__(self) -> str:
        return f"<Project {self.name!r}>"
