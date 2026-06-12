"""
Storage Service
~~~~~~~~~~~~~~~~

Generic JSON file-based persistence engine for the Molecular platform.
All data is stored as individual JSON files under ``instance/data/<entity_type>/<id>.json``.

This replaces the SQLAlchemy ORM entirely.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import current_app


class StorageService:
    """Generic CRUD operations against JSON files in ``instance/data/``."""

    DATA_DIR = "data"

    @staticmethod
    def _get_data_dir() -> Path:
        """Return the path to the data directory within the instance folder."""
        instance = Path(current_app.instance_path)
        data_dir = instance / StorageService.DATA_DIR
        os.makedirs(data_dir, exist_ok=True)
        return data_dir

    @staticmethod
    def _entity_dir(entity_type: str) -> Path:
        """Return the directory for a specific entity type."""
        d = StorageService._get_data_dir() / entity_type
        os.makedirs(d, exist_ok=True)
        return d

    @staticmethod
    def _file_path(entity_type: str, entity_id: str) -> Path:
        """Return the full path to an entity's JSON file."""
        return StorageService._entity_dir(entity_type) / f"{entity_id}.json"

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _generate_id() -> str:
        return str(uuid.uuid4())

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    @staticmethod
    def create(entity_type: str, data: dict) -> dict:
        """Create a new entity record.

        If ``data`` does not contain an ``id`` key, a UUID is generated.
        Returns the saved dict.
        """
        if "id" not in data or not data["id"]:
            data["id"] = StorageService._generate_id()
        if "created_at" not in data:
            data["created_at"] = StorageService._now_iso()
        if "updated_at" not in data:
            data["updated_at"] = StorageService._now_iso()

        path = StorageService._file_path(entity_type, data["id"])
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return data

    @staticmethod
    def get(entity_type: str, entity_id: str) -> dict | None:
        """Return an entity dict by ID, or ``None`` if not found."""
        path = StorageService._file_path(entity_type, entity_id)
        if not path.exists():
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return None

    @staticmethod
    def list(entity_type: str) -> list[dict]:
        """Return all entities of a given type."""
        directory = StorageService._entity_dir(entity_type)
        results: list[dict] = []
        if not directory.exists():
            return results
        for fpath in sorted(directory.iterdir()):
            if fpath.suffix == ".json":
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        results.append(json.load(f))
                except (json.JSONDecodeError, OSError):
                    continue
        return results

    @staticmethod
    def update(entity_type: str, entity_id: str, updates: dict) -> dict | None:
        """Update an entity by ID. Returns the updated dict or ``None``."""
        data = StorageService.get(entity_type, entity_id)
        if data is None:
            return None
        data.update(updates)
        data["updated_at"] = StorageService._now_iso()
        path = StorageService._file_path(entity_type, entity_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return data

    @staticmethod
    def delete(entity_type: str, entity_id: str) -> bool:
        """Delete an entity by ID. Returns ``True`` if deleted."""
        path = StorageService._file_path(entity_type, entity_id)
        if not path.exists():
            return False
        path.unlink(missing_ok=True)
        return True

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    @staticmethod
    def query(entity_type: str, **filters) -> list[dict]:
        """Return entities matching all provided filter criteria."""
        results = StorageService.list(entity_type)
        if not filters:
            return results
        matched: list[dict] = []
        for item in results:
            if all(item.get(k) == v for k, v in filters.items()):
                matched.append(item)
        return matched

    @staticmethod
    def count(entity_type: str, **filters) -> int:
        """Return the count of entities matching filter criteria."""
        if not filters:
            return len(StorageService.list(entity_type))
        return len(StorageService.query(entity_type, **filters))

    @staticmethod
    def query_one(entity_type: str, **filters) -> dict | None:
        """Return the first entity matching all filter criteria, or ``None``."""
        results = StorageService.query(entity_type, **filters)
        return results[0] if results else None
