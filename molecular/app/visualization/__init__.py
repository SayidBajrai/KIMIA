"""
Visualization Module
~~~~~~~~~~~~~~~~~~~~

Provides the architecture for 3D molecular viewing (via NGL Viewer / Mol*)
as well as 2D scientific charts (via Plotly).

The viewer is designed for a split-panel UI with inspector sidebar and
sequence explorer.
"""

from .viewer import MolecularViewer

__all__ = ["MolecularViewer"]
