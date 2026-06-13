"""
Protein Service
~~~~~~~~~~~~~~~

Business-logic layer for managing protein entities, file uploads, and
basic sequence/structure metadata extraction.

Uses :class:`~kimia.app.services.storage_service.StorageService`
for all data persistence (JSON files).
"""

import os
from typing import Any
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from ..models import Protein
from .storage_service import StorageService


ALLOWED_EXTENSIONS = {"pdb", "mmcif", "cif", "fasta", "fa", "mol2", "sdf"}


class ProteinService:
    """CRUD and analysis operations for ``Protein``."""

    @staticmethod
    def create(
        name: str,
        project_id: str,
        filename: str,
        file_format: str,
        file_path: str | None = None,
        **extra,
    ) -> dict:
        """Create a new protein record. Returns the saved dict."""
        data = {
            "name": name,
            "project_id": project_id,
            "filename": filename,
            "file_format": file_format.lower(),
            "file_path": file_path,
        }
        data.update(extra)
        return StorageService.create(Protein.ENTITY_TYPE, data)

    @staticmethod
    def get_by_id(protein_id: str) -> Protein | None:
        """Return a Protein model by its UUID, or ``None``."""
        data = StorageService.get(Protein.ENTITY_TYPE, protein_id)
        if data is None:
            return None
        return Protein.from_dict(data)

    @staticmethod
    def list_by_project(
        project_id: str, page: int = 1, per_page: int = 20
    ) -> Any:
        """Return a paginated list of proteins for a given project."""
        all_proteins = StorageService.query(Protein.ENTITY_TYPE, project_id=project_id)
        all_proteins.sort(key=lambda p: p.get("created_at", ""), reverse=True)

        total = len(all_proteins)
        pages = max(1, (total + per_page - 1) // per_page)
        start = (page - 1) * per_page
        end = start + per_page
        items = all_proteins[start:end]

        from .project_service import _PaginatedResult
        return _PaginatedResult(
            items=items,
            page=page,
            per_page=per_page,
            total=total,
            pages=pages,
        )

    @staticmethod
    def delete(protein_id: str) -> bool:
        """Remove a protein record and its file from disk."""
        protein = ProteinService.get_by_id(protein_id)
        if not protein:
            return False
        # Remove file from disk
        file_path = protein.file_path
        if file_path and os.path.isfile(file_path):
            os.remove(file_path)
        return StorageService.delete(Protein.ENTITY_TYPE, protein_id)

    @staticmethod
    def is_allowed_file(filename: str) -> bool:
        """Check whether the file extension is in the allowed set."""
        return (
            "." in filename
            and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
        )

    @staticmethod
    def save_upload(file: FileStorage, upload_dir: str) -> str:
        """Save an uploaded kimia file to *upload_dir* and return the path."""
        os.makedirs(upload_dir, exist_ok=True)
        safe_name = secure_filename(file.filename or "upload")
        dest = os.path.join(upload_dir, safe_name)
        file.save(dest)
        return dest

    @staticmethod
    def detect_format(filename: str) -> str | None:
        """Detect the kimia file format from the extension."""
        if "." not in filename:
            return None
        ext = filename.rsplit(".", 1)[1].lower()
        if ext in ALLOWED_EXTENSIONS:
            return ext
        return None

    @staticmethod
    def estimate_sequence_length(sequence: str | None) -> int | None:
        """Return the length of an amino-acid sequence string."""
        if not sequence:
            return None
        return len(sequence.strip())
