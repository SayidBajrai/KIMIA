"""
Project Service
~~~~~~~~~~~~~~~

Business-logic layer for managing research projects.

Uses :class:`~kimia.app.services.storage_service.StorageService`
for all data persistence (JSON files).
"""

from datetime import datetime, timezone
from typing import Any

from ..models import Experiment, Protein, Project
from .storage_service import StorageService


def _enrich_project(project: dict) -> dict:
    """Attach live protein and experiment counts to a project dict."""
    project_id = project["id"]
    project["protein_count"] = StorageService.count(
        Protein.ENTITY_TYPE, project_id=project_id
    )
    project["experiment_count"] = StorageService.count(
        Experiment.ENTITY_TYPE, project_id=project_id
    )
    return project


class ProjectService:
    """CRUD and query operations for ``Project``."""

    @staticmethod
    def create(name: str, description: str = "") -> dict:
        """Create a new project. Returns the saved dict."""
        project = Project(name=name, description=description)
        return StorageService.create(Project.ENTITY_TYPE, project.to_dict())

    @staticmethod
    def get_by_id(project_id: str) -> dict | None:
        """Return a project dict by its UUID, or ``None``."""
        project = StorageService.get(Project.ENTITY_TYPE, project_id)
        if project is None:
            return None
        return _enrich_project(project)

    @staticmethod
    def list_active(page: int = 1, per_page: int = 20) -> Any:
        """Return a paginated list of non-archived projects.

        Returns a simple namespace-like object with ``items`` and
        ``total``, ``page``, ``pages``, ``has_prev``, ``has_next``,
        ``prev_num``, ``next_num`` attributes for template compatibility.
        """
        all_projects = StorageService.list(Project.ENTITY_TYPE)
        active = [p for p in all_projects if not p.get("archived", False)]
        active.sort(key=lambda p: p.get("updated_at", ""), reverse=True)

        total = len(active)
        pages = max(1, (total + per_page - 1) // per_page)
        start = (page - 1) * per_page
        end = start + per_page
        items = [_enrich_project(p) for p in active[start:end]]

        return _PaginatedResult(
            items=items,
            page=page,
            per_page=per_page,
            total=total,
            pages=pages,
        )

    @staticmethod
    def list_all(page: int = 1, per_page: int = 20) -> Any:
        """Return a paginated list of all projects."""
        all_projects = StorageService.list(Project.ENTITY_TYPE)
        all_projects.sort(key=lambda p: p.get("updated_at", ""), reverse=True)

        total = len(all_projects)
        pages = max(1, (total + per_page - 1) // per_page)
        start = (page - 1) * per_page
        end = start + per_page
        items = [_enrich_project(p) for p in all_projects[start:end]]

        return _PaginatedResult(
            items=items,
            page=page,
            per_page=per_page,
            total=total,
            pages=pages,
        )

    @staticmethod
    def update(project_id: str, **kwargs) -> dict | None:
        """Update project fields.  Returns ``None`` if not found."""
        return StorageService.update(Project.ENTITY_TYPE, project_id, kwargs)

    @staticmethod
    def archive(project_id: str) -> bool:
        """Soft-delete (archive) a project."""
        result = StorageService.update(Project.ENTITY_TYPE, project_id, {"archived": True})
        return result is not None

    @staticmethod
    def delete(project_id: str) -> bool:
        """Permanently remove a project and cascade-delete its related data.

        Proteins and experiments belonging to the project are removed first
        so that no orphaned records are left behind in storage.
        """
        for protein in StorageService.query(Protein.ENTITY_TYPE, project_id=project_id):
            StorageService.delete(Protein.ENTITY_TYPE, protein["id"])
        for experiment in StorageService.query(
            Experiment.ENTITY_TYPE, project_id=project_id
        ):
            StorageService.delete(Experiment.ENTITY_TYPE, experiment["id"])
        return StorageService.delete(Project.ENTITY_TYPE, project_id)


class _PaginatedResult:
    """Simple pagination container for list views."""

    def __init__(self, items, page, per_page, total, pages):
        self.items = items
        self.page = page
        self.per_page = per_page
        self.total = total
        self.pages = pages
        self.has_prev = page > 1
        self.has_next = page < pages
        self.prev_num = page - 1 if self.has_prev else None
        self.next_num = page + 1 if self.has_next else None
