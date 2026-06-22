"""
Compound Model
~~~~~~~~~~~~~~

Small-molecule entry in the compound library (SMILES, descriptors, metadata).
"""

import uuid
from datetime import datetime, timezone


class Compound:
    """A small-molecule compound in the library."""

    ENTITY_TYPE = "compounds"

    def __init__(self, **kwargs):
        self.id = kwargs.get("id", str(uuid.uuid4()))
        self.name = kwargs.get("name", "")
        self.smiles = kwargs.get("smiles", "")
        self.inchikey = kwargs.get("inchikey")
        self.inchi = kwargs.get("inchi")
        self.formula = kwargs.get("formula", "")
        self.cas = kwargs.get("cas", "")
        self.pubchem_cid = kwargs.get("pubchem_cid", "")
        self.source = kwargs.get("source", "")
        self.notes = kwargs.get("notes", "")
        self.descriptors = kwargs.get("descriptors") or {}
        self.created_at = kwargs.get("created_at", datetime.now(timezone.utc).isoformat())
        self.updated_at = kwargs.get("updated_at", datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "smiles": self.smiles,
            "inchikey": self.inchikey,
            "inchi": self.inchi,
            "formula": self.formula,
            "cas": self.cas,
            "pubchem_cid": self.pubchem_cid,
            "source": self.source,
            "notes": self.notes,
            "descriptors": self.descriptors,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Compound":
        return cls(**data)
