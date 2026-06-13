"""
Simulation Engine & Plugin Base
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the abstract plugin interface and the orchestration engine that
routes simulation runs to the appropriate backend.
"""

from abc import ABC, abstractmethod
from typing import Any


class SimulationPlugin(ABC):
    """Base class for all simulation backends (OpenMM, GROMACS, Rosetta …)."""

    @abstractmethod
    def name(self) -> str:
        """Human-readable plugin name."""
        ...

    @abstractmethod
    def run(self, parameters: dict[str, Any]) -> dict[str, Any]:
        """Execute a simulation and return results.

        Parameters
        ----------
        parameters : dict
            Simulation parameters (steps, temperature, force-field, …).

        Returns
        -------
        dict
            Results payload (energies, trajectories, logs, …).
        """
        ...

    def validate(self, parameters: dict[str, Any]) -> list[str]:
        """Return a list of validation errors (empty = valid)."""
        return []


class SimulationEngine:
    """Orchestrates simulation runs across registered plugins."""

    def __init__(self):
        self._plugins: dict[str, SimulationPlugin] = {}

    def register_plugin(self, key: str, plugin: SimulationPlugin) -> None:
        """Register a simulation backend under *key*."""
        self._plugins[key] = plugin

    def unregister_plugin(self, key: str) -> None:
        """Remove a registered backend."""
        self._plugins.pop(key, None)

    def list_plugins(self) -> list[str]:
        """Return the keys of all registered plugins."""
        return list(self._plugins.keys())

    def run(self, plugin_key: str, parameters: dict[str, Any]) -> dict[str, Any]:
        """Run a simulation using the specified plugin.

        Raises
        ------
        KeyError
            If *plugin_key* is not registered.
        ValueError
            If parameter validation fails.
        """
        plugin = self._plugins.get(plugin_key)
        if not plugin:
            raise KeyError(f"Unknown simulation plugin: {plugin_key!r}")

        errors = plugin.validate(parameters)
        if errors:
            raise ValueError(f"Validation errors: {errors}")

        return plugin.run(parameters)
