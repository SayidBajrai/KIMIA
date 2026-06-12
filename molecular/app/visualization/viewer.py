"""
Molecular Viewer
~~~~~~~~~~~~~~~~

Architecture for the embedded 3D molecular viewer.

The viewer is designed to wrap NGL Viewer (or Mol*) via a JavaScript
component in the browser.  The Python side prepares the data payloads
(PDB strings, selection queries, colour schemes) and the frontend
renders them.

Currently provides stub / configuration helpers.
"""

from typing import Any


class MolecularViewer:
    """Configuration and data preparation for the 3D molecular viewer."""

    # Supported colour schemes
    COLOR_SCHEMES: dict[str, str] = {
        "chain": "Chain-based colouring",
        "residue": "Residue type colouring",
        "atom": "Atom element colouring",
        "bfactor": "B-factor (temperature) colouring",
        "hydrophobicity": "Kyte-Doolittle hydrophobicity scale",
        "secondary_structure": "Secondary structure (helix/sheet/loop)",
        "electrostatic": "Electrostatic surface potential",
    }

    # Supported representations
    REPRESENTATIONS: dict[str, str] = {
        "cartoon": "Cartoon / ribbon",
        "ball_and_stick": "Ball-and-stick",
        "surface": "Molecular surface",
        "licorice": "Licorice / wireframe",
        "spacefill": "Space-filling (CPK)",
        "backbone": "Backbone trace",
        "ribbon": "Ribbon diagram",
    }

    def __init__(self):
        self._selections: list[dict[str, Any]] = []
        self._measurements: list[dict[str, Any]] = []

    def add_selection(
        self,
        chain: str | None = None,
        residue_range: tuple[int, int] | None = None,
        atom_name: str | None = None,
    ) -> None:
        """Register a selection for highlighting / inspection."""
        sel: dict[str, Any] = {}
        if chain:
            sel["chain"] = chain
        if residue_range:
            sel["resi"] = f"{residue_range[0]}-{residue_range[1]}"
        if atom_name:
            sel["atom"] = atom_name
        self._selections.append(sel)

    def add_distance_measurement(
        self, atom_1: tuple[str, int, str], atom_2: tuple[str, int, str]
    ) -> None:
        """Register a distance measurement between two atoms.

        Each tuple is (chain, residue_number, atom_name).
        """
        self._measurements.append(
            {
                "atom1": {"chain": atom_1[0], "resi": atom_1[1], "atom": atom_1[2]},
                "atom2": {"chain": atom_2[0], "resi": atom_2[1], "atom": atom_2[2]},
            }
        )

    def get_viewer_config(self) -> dict[str, Any]:
        """Return the full configuration dict to pass to the frontend viewer."""
        return {
            "selections": self._selections,
            "measurements": self._measurements,
            "color_schemes": self.COLOR_SCHEMES,
            "representations": self.REPRESENTATIONS,
        }
