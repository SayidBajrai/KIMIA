"""
Chemistry Service
~~~~~~~~~~~~~~~~~

Cheminformatics helpers. Uses RDKit when installed; degrades gracefully otherwise.
"""

from __future__ import annotations


class ChemistryService:
    """Thin wrapper around RDKit with safe fallbacks."""

    _rdkit = None
    _checked = False

    @classmethod
    def _load_rdkit(cls):
        if cls._checked:
            return cls._rdkit
        cls._checked = True
        try:
            from rdkit import Chem  # noqa: F401

            cls._rdkit = Chem
        except ImportError:
            cls._rdkit = None
        return cls._rdkit

    @classmethod
    def available(cls) -> bool:
        return cls._load_rdkit() is not None

    @classmethod
    def inchikey(cls, smiles: str) -> str | None:
        Chem = cls._load_rdkit()
        if Chem is None or not smiles:
            return None
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        try:
            from rdkit.Chem.inchi import MolToInchiKey

            return MolToInchiKey(mol)
        except Exception:
            return None
