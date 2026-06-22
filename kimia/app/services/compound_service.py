"""
Compound Service
~~~~~~~~~~~~~~~~

CRUD for the small-molecule compound library.
"""

from __future__ import annotations

from ..models import Compound
from .storage_service import StorageService


class CompoundService:
    """Manage compounds stored as JSON in instance/data/compounds/."""

    @staticmethod
    def create(
        *,
        name: str,
        smiles: str,
        source: str = "",
        cas: str = "",
        pubchem_cid: str = "",
        inchikey: str | None = None,
        formula: str = "",
        notes: str = "",
        descriptors: dict | None = None,
    ) -> dict:
        compound = Compound(
            name=name,
            smiles=smiles,
            source=source,
            cas=cas,
            pubchem_cid=pubchem_cid,
            inchikey=inchikey,
            formula=formula,
            notes=notes,
            descriptors=descriptors or {},
        )
        return StorageService.create(Compound.ENTITY_TYPE, compound.to_dict())

    @staticmethod
    def find_by_inchikey(inchikey: str) -> dict | None:
        if not inchikey:
            return None
        for item in StorageService.list(Compound.ENTITY_TYPE):
            if item.get("inchikey") == inchikey:
                return item
        return None

    @staticmethod
    def list_all() -> list[dict]:
        return StorageService.list(Compound.ENTITY_TYPE)
