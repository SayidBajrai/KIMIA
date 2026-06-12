"""
Experiment Service
~~~~~~~~~~~~~~~~~~

Business-logic layer for managing experiments.

Uses :class:`~molecular.app.services.storage_service.StorageService`
for all data persistence (JSON files).
"""

from datetime import datetime, timezone
from typing import Any

from ..models import Experiment
from .storage_service import StorageService


class ExperimentService:
    """CRUD and status-tracking operations for ``Experiment``."""

    @staticmethod
    def create(
        name: str,
        project_id: str,
        experiment_type: str = "analysis",
        protein_id: str | None = None,
        description: str = "",
        parameters: dict | None = None,
    ) -> dict:
        """Create a new experiment. Returns the saved dict."""
        data = {
            "name": name,
            "project_id": project_id,
            "protein_id": protein_id,
            "experiment_type": experiment_type,
            "description": description,
            "parameters": parameters or {},
            "status": "pending",
            "progress": 0.0,
        }
        return StorageService.create(Experiment.ENTITY_TYPE, data)

    @staticmethod
    def get_by_id(experiment_id: str) -> dict | None:
        """Return an experiment dict by its UUID, or ``None``."""
        return StorageService.get(Experiment.ENTITY_TYPE, experiment_id)

    @staticmethod
    def list_by_project(
        project_id: str, page: int = 1, per_page: int = 20
    ) -> Any:
        """Return a paginated list of experiments for a project."""
        all_exps = StorageService.query(Experiment.ENTITY_TYPE, project_id=project_id)
        all_exps.sort(key=lambda e: e.get("created_at", ""), reverse=True)

        total = len(all_exps)
        pages = max(1, (total + per_page - 1) // per_page)
        start = (page - 1) * per_page
        end = start + per_page
        items = all_exps[start:end]

        from .project_service import _PaginatedResult
        return _PaginatedResult(
            items=items,
            page=page,
            per_page=per_page,
            total=total,
            pages=pages,
        )

    @staticmethod
    def update_status(
        experiment_id: str, status: str, progress: float | None = None
    ) -> dict | None:
        """Update the status and optionally the progress of an experiment."""
        updates = {"status": status}
        if progress is not None:
            updates["progress"] = progress
        if status in ("completed", "failed"):
            updates["completed_at"] = datetime.now(timezone.utc).isoformat()
        return StorageService.update(Experiment.ENTITY_TYPE, experiment_id, updates)

    @staticmethod
    def save_results(experiment_id: str, results: dict) -> dict | None:
        """Store JSON results for a completed experiment."""
        updates = {
            "results": results,
            "status": "completed",
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }
        return StorageService.update(Experiment.ENTITY_TYPE, experiment_id, updates)

    @staticmethod
    def delete(experiment_id: str) -> bool:
        """Remove an experiment."""
        return StorageService.delete(Experiment.ENTITY_TYPE, experiment_id)
