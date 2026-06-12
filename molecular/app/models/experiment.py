"""
Experiment Model
~~~~~~~~~~~~~~~~

An *Experiment* captures a unit of work performed on a protein (or set of
proteins).  Examples: mutation analysis, energy minimization, docking
simulation, or a folding run.

This is a plain Python class (not a SQLAlchemy model). Data is persisted
via :class:`~molecular.app.services.storage_service.StorageService`.
"""

import uuid
from datetime import datetime, timezone


class Experiment:
    """A named experiment linked to a project and (optionally) a protein."""

    ENTITY_TYPE = "experiments"

    def __init__(self, **kwargs):
        self.id = kwargs.get("id", str(uuid.uuid4()))
        self.name = kwargs.get("name", "")
        self.description = kwargs.get("description", "")
        self.experiment_type = kwargs.get(
            "experiment_type", "analysis"
        )  # analysis, simulation, design, ai

        # Status tracking
        self.status = kwargs.get("status", "pending")  # pending, running, completed, failed
        self.progress = kwargs.get("progress", 0.0)

        # JSON payloads
        self.parameters = kwargs.get("parameters")
        self.results = kwargs.get("results")

        # Timestamps
        self.created_at = kwargs.get(
            "created_at", datetime.now(timezone.utc).isoformat()
        )
        self.updated_at = kwargs.get(
            "updated_at", datetime.now(timezone.utc).isoformat()
        )
        self.completed_at = kwargs.get("completed_at")

        # Foreign keys
        self.project_id = kwargs.get("project_id")
        self.protein_id = kwargs.get("protein_id")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "experiment_type": self.experiment_type,
            "status": self.status,
            "progress": self.progress,
            "parameters": self.parameters,
            "results": self.results,
            "project_id": self.project_id,
            "protein_id": self.protein_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Experiment":
        return cls(**data)

    def __repr__(self) -> str:
        return f"<Experiment {self.name!r} [{self.experiment_type}]>"
