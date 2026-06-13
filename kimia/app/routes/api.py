"""
API Blueprint
~~~~~~~~~~~~~

RESTful JSON endpoints for programmatic access and AJAX interactions
from the frontend.

All routes are prefixed with ``/api`` (configured in the application
factory).
"""

import json

from flask import Blueprint, jsonify, request

from ..services import ExperimentService, ProjectService, ProteinService

api_bp = Blueprint("api", __name__)


# ---- Health check ---------------------------------------------------------


@api_bp.route("/health")
def health():
    """Basic health-check endpoint."""
    return jsonify({"status": "ok", "version": "0.1.0"})


# ---- Projects --------------------------------------------------------------


@api_bp.route("/projects")
def api_list_projects():
    """Return all active projects as JSON."""
    pagination = ProjectService.list_active(page=1, per_page=100)
    return jsonify(
        {
            "data": [p.to_dict() for p in pagination.items],
            "total": pagination.total,
        }
    )


@api_bp.route("/projects/<project_id>")
def api_get_project(project_id: str):
    """Return a single project as JSON."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        return jsonify({"error": "Not found"}), 404
    return jsonify(project.to_dict())


# ---- Proteins --------------------------------------------------------------


@api_bp.route("/projects/<project_id>/proteins")
def api_list_proteins(project_id: str):
    """Return all proteins for a given project."""
    pagination = ProteinService.list_by_project(project_id)
    return jsonify(
        {
            "data": [p.to_dict() for p in pagination.items],
            "total": pagination.total,
        }
    )


@api_bp.route("/proteins/<protein_id>")
def api_get_protein(protein_id: str):
    """Return a single protein as JSON."""
    protein = ProteinService.get_by_id(protein_id)
    if not protein:
        return jsonify({"error": "Not found"}), 404
    return jsonify(protein.to_dict())


# ---- Experiments -----------------------------------------------------------


@api_bp.route("/projects/<project_id>/experiments")
def api_list_experiments(project_id: str):
    """Return all experiments for a given project."""
    pagination = ExperimentService.list_by_project(project_id)
    return jsonify(
        {
            "data": [e.to_dict() for e in pagination.items],
            "total": pagination.total,
        }
    )


@api_bp.route("/experiments/<experiment_id>")
def api_get_experiment(experiment_id: str):
    """Return a single experiment as JSON."""
    experiment = ExperimentService.get_by_id(experiment_id)
    if not experiment:
        return jsonify({"error": "Not found"}), 404
    return jsonify(experiment.to_dict())


@api_bp.route("/experiments/<experiment_id>/results")
def api_get_experiment_results(experiment_id: str):
    """Return the results payload of an experiment."""
    experiment = ExperimentService.get_by_id(experiment_id)
    if not experiment:
        return jsonify({"error": "Not found"}), 404
    results = experiment.results or {}
    return jsonify(results)
