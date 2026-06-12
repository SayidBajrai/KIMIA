"""
Protein Model
~~~~~~~~~~~~~

Represents a single protein structure loaded from a PDB, mmCIF, FASTA,
MOL2, or SDF file.  Each protein belongs to exactly one project.

This is a plain Python class (not a SQLAlchemy model). Data is persisted
via :class:`~molecular.app.services.storage_service.StorageService`.
"""

import uuid
from datetime import datetime, timezone


class Protein:
    """A protein molecule entity with structural and sequence data."""

    ENTITY_TYPE = "proteins"

    def __init__(self, **kwargs):
        self.id = kwargs.get("id", str(uuid.uuid4()))
        self.name = kwargs.get("name", "")

        # File metadata
        self.filename = kwargs.get("filename", "")
        self.file_format = kwargs.get("file_format", "")  # pdb, mmcif, fasta, mol2, sdf
        self.file_path = kwargs.get("file_path")

        # Biological identifiers
        self.uniprot_id = kwargs.get("uniprot_id")
        self.pdb_id = kwargs.get("pdb_id")
        self.organism = kwargs.get("organism")
        self.organism_tax_id = kwargs.get("organism_tax_id")
        self.sequence = kwargs.get("sequence")
        self.sequence_length = kwargs.get("sequence_length")

        # Analysis metadata
        self.molecular_weight = kwargs.get("molecular_weight")
        self.theoretical_pi = kwargs.get("theoretical_pi")
        self.secondary_structure_json = kwargs.get("secondary_structure_json")

        # Timestamps
        self.created_at = kwargs.get(
            "created_at", datetime.now(timezone.utc).isoformat()
        )
        self.updated_at = kwargs.get(
            "updated_at", datetime.now(timezone.utc).isoformat()
        )

        # Foreign keys
        self.project_id = kwargs.get("project_id")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "filename": self.filename,
            "file_format": self.file_format,
            "file_path": self.file_path,
            "project_id": self.project_id,
            "uniprot_id": self.uniprot_id,
            "pdb_id": self.pdb_id,
            "organism": self.organism,
            "organism_tax_id": self.organism_tax_id,
            "sequence": self.sequence,
            "sequence_length": self.sequence_length,
            "molecular_weight": self.molecular_weight,
            "theoretical_pi": self.theoretical_pi,
            "secondary_structure_json": self.secondary_structure_json,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Protein":
        return cls(**data)

    def __repr__(self) -> str:
        return f"<Protein {self.name!r} [{self.file_format}]>"
