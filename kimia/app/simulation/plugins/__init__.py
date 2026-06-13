"""
Simulation Plugin Implementations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Concrete plugins for the simulation framework.

Available plugins:
- OpenMMPlugin    — OpenMM kimia dynamics (Python, pip install)
- GROMACSPlugin   — GROMACS kimia dynamics (external CLI)
- RosettaPlugin   — Rosetta macrokimia modeling (external CLI)
"""

from .openmm_plugin import OpenMMPlugin
from .gromacs_plugin import GROMACSPlugin
from .rosetta_plugin import RosettaPlugin

__all__ = ["OpenMMPlugin", "GROMACSPlugin", "RosettaPlugin"]
