"""
Rosetta Simulation Plugin
~~~~~~~~~~~~~~~~~~~~~~~~~

Plugin for the Rosetta macromolecular modeling suite.

Requires Rosetta to be installed on the system.  Rosetta is a
commercial/academic software suite available from:
https://www.rosettacommons.org/

This plugin provides a scaffold for:
- Protein structure refinement (relax)
- Mutation scanning (ddG prediction)
- Docking protocols
- Folding simulations
"""

import os
import subprocess
from typing import Any
from ..engine import SimulationPlugin


class RosettaPlugin(SimulationPlugin):
    """Simulation backend using Rosetta for protein modeling."""

    ROSETTA_EXECUTABLES = {
        "relax": "relax.default.linuxgccrelease",
        "ddg_monomer": "ddg_monomer.default.linuxgccrelease",
        "docking": "docking_protocol.default.linuxgccrelease",
        "folding": "abinitio_relax.default.linuxgccrelease",
    }

    def name(self) -> str:
        return "Rosetta"

    def validate(self, parameters: dict[str, Any]) -> list[str]:
        errors = []
        if "protocol" not in parameters:
            errors.append("'protocol' is required (relax, ddg_monomer, docking, folding).")
        if "pdb_file" not in parameters and "protein_id" not in parameters:
            errors.append("Either 'pdb_file' or 'protein_id' is required.")
        return errors

    def run(self, parameters: dict[str, Any]) -> dict[str, Any]:
        protocol = parameters.get("protocol", "relax")
        rosetta_dir = parameters.get("rosetta_dir", os.environ.get("ROSETTA_DIR", ""))

        has_rosetta = bool(rosetta_dir) or bool(os.environ.get("ROSETTA_DIR"))

        if not has_rosetta:
            return {
                "status": "not_installed",
                "message": (
                    "Rosetta is not configured. Set the ROSETTA_DIR environment "
                    "variable to your Rosetta installation path, or pass "
                    "'rosetta_dir' in parameters."
                ),
                "parameters": parameters,
            }

        return {
            "status": "configured",
            "engine": "Rosetta",
            "protocol": protocol,
            "rosetta_dir": rosetta_dir or os.environ.get("ROSETTA_DIR", ""),
            "message": "Rosetta plugin is configured. Set ROSETTA_DIR to run simulations.",
        }
