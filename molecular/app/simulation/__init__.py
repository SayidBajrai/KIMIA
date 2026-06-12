"""
Simulation Framework
~~~~~~~~~~~~~~~~~~~~

Extensible plugin-based architecture for molecular dynamics, docking,
energy minimisation, and folding simulations.

Plugins
-------
* ``OpenMMPlugin``   — OpenMM molecular dynamics (Python)
* ``GROMACSPlugin``  — GROMACS molecular dynamics (external CLI)
* ``RosettaPlugin``  — Coming soon
* ``PyRosettaPlugin`` — Coming soon

Usage
-----
    from simulation import SimulationEngine
    from simulation.plugins import OpenMMPlugin

    engine = SimulationEngine()
    engine.register_plugin("openmm", OpenMMPlugin())
    result = engine.run("openmm", {"steps": 10_000, "temperature": 300})
"""

from .engine import SimulationEngine, SimulationPlugin
from . import plugins

__all__ = ["SimulationEngine", "SimulationPlugin", "plugins"]
