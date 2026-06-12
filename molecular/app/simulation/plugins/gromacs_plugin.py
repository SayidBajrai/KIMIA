"""
GROMACS Simulation Plugin
~~~~~~~~~~~~~~~~~~~~~~~~~

Plugin for the GROMACS molecular dynamics engine.

Requires GROMACS to be installed on the system and available in PATH.
This plugin runs GROMACS commands (gmx) as subprocesses.

This plugin is a **scaffold** — it validates parameters and documents
the expected interface.
"""

import os
import subprocess
from typing import Any
from ..engine import SimulationPlugin


class GROMACSPlugin(SimulationPlugin):
    """Simulation backend using GROMACS for molecular dynamics."""

    def name(self) -> str:
        return "GROMACS"

    def validate(self, parameters: dict[str, Any]) -> list[str]:
        errors = []
        if "steps" not in parameters:
            errors.append("'steps' is required.")
        if "pdb_file" not in parameters and "protein_id" not in parameters:
            errors.append("Either 'pdb_file' or 'protein_id' is required.")
        return errors

    def run(self, parameters: dict[str, Any]) -> dict[str, Any]:
        """Run a GROMACS simulation.

        Parameters
        ----------
        parameters : dict
            Keys:
            - steps : int         — Number of MD steps
            - pdb_file : str      — Path to input PDB file
            - force_field : str   — Force field (default "amber99sb-ildn")
            - water : str         — Water model (default "tip3p")
            - box_type : str      — Box type (default "dodecahedron")
            - box_distance : float — Distance from protein to box edge (nm)

        Returns
        -------
        dict
            Results stub.
        """
        pdb_file = parameters.get("pdb_file", "")
        steps = int(parameters.get("steps", 1000))
        force_field = parameters.get("force_field", "amber99sb-ildn")

        # Check if gmx is available
        has_gmx = False
        try:
            result = subprocess.run(
                ["gmx", "--version"],
                capture_output=True, text=True, timeout=5
            )
            has_gmx = result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        if not has_gmx:
            return {
                "status": "not_installed",
                "message": (
                    "GROMACS (gmx) is not installed or not in PATH. "
                    "Install GROMACS from https://www.gromacs.org/"
                ),
                "parameters": parameters,
            }

        return {
            "status": "configured",
            "engine": "GROMACS",
            "force_field": force_field,
            "steps": steps,
            "pdb_file": pdb_file,
            "message": "GROMACS plugin is configured. Install GROMACS to run simulations.",
        }
