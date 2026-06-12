"""
Simulation Blueprint
~~~~~~~~~~~~~~~~~~~~

Routes for running and monitoring molecular dynamics simulations.
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from ..services import ProjectService, ProteinService
from ..simulation import SimulationEngine
from ..simulation.plugins import OpenMMPlugin, GROMACSPlugin

simulation_bp = Blueprint("simulation", __name__, url_prefix="/projects/<project_id>/simulation")


def _get_engine():
    """Create a SimulationEngine pre-loaded with available plugins."""
    engine = SimulationEngine()
    engine.register_plugin("openmm", OpenMMPlugin())
    engine.register_plugin("gromacs", GROMACSPlugin())
    return engine


@simulation_bp.route("/")
def simulation_index(project_id: str):
    """Show the simulation workspace for a project."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    engine = _get_engine()
    proteins = ProteinService.list_by_project(project_id, per_page=100).items

    return render_template(
        "simulation/index.html",
        project=project,
        proteins=proteins,
        plugins=engine.list_plugins(),
    )


@simulation_bp.route("/run", methods=["POST"])
def run_simulation(project_id: str):
    """Run a simulation with the specified plugin and parameters."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    plugin_key = request.form.get("plugin", "openmm")
    protein_id = request.form.get("protein_id", "")

    protein = ProteinService.get_by_id(protein_id) if protein_id else None

    parameters = {
        "steps": int(request.form.get("steps", 1000)),
        "temperature": float(request.form.get("temperature", 300.0)),
        "protein_id": protein_id,
    }

    if protein and protein.get("file_path"):
        parameters["pdb_file"] = protein["file_path"]

    engine = _get_engine()

    try:
        result = engine.run(plugin_key, parameters)
        # Store result in flash for now (in production, create an Experiment)
        if result.get("status") == "not_installed":
            flash(f"Simulation engine '{plugin_key}' is not installed: {result.get('message')}", "warning")
        else:
            flash(f"Simulation configured: {result.get('steps')} steps at {result.get('temperature')}K using {plugin_key}.", "success")
    except (KeyError, ValueError) as exc:
        flash(f"Simulation error: {exc}", "error")

    return redirect(url_for("simulation.simulation_index", project_id=project_id))


@simulation_bp.route("/api/plugins")
def list_plugins_api(project_id: str):
    """Return available simulation plugins as JSON."""
    engine = _get_engine()
    return jsonify({"plugins": engine.list_plugins()})
