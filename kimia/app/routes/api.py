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


def _as_dict(obj):
    """Coerce a service result (dict or model object) to a plain dict.

    Services back onto JSON storage and may return either raw dicts or
    lightweight model objects that expose ``to_dict()``. This normalises
    both so the API layer never has to care which it received.
    """
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj
    return obj.to_dict()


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
            "data": [_as_dict(p) for p in pagination.items],
            "total": pagination.total,
        }
    )


@api_bp.route("/projects/<project_id>")
def api_get_project(project_id: str):
    """Return a single project as JSON."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        return jsonify({"error": "Not found"}), 404
    return jsonify(_as_dict(project))


# ---- Proteins --------------------------------------------------------------


@api_bp.route("/projects/<project_id>/proteins")
def api_list_proteins(project_id: str):
    """Return all proteins for a given project."""
    pagination = ProteinService.list_by_project(project_id)
    return jsonify(
        {
            "data": [_as_dict(p) for p in pagination.items],
            "total": pagination.total,
        }
    )


@api_bp.route("/proteins/<protein_id>")
def api_get_protein(protein_id: str):
    """Return a single protein as JSON."""
    protein = ProteinService.get_by_id(protein_id)
    if not protein:
        return jsonify({"error": "Not found"}), 404
    return jsonify(_as_dict(protein))


# ---- Experiments -----------------------------------------------------------


@api_bp.route("/projects/<project_id>/experiments")
def api_list_experiments(project_id: str):
    """Return all experiments for a given project."""
    pagination = ExperimentService.list_by_project(project_id)
    return jsonify(
        {
            "data": [_as_dict(e) for e in pagination.items],
            "total": pagination.total,
        }
    )


@api_bp.route("/experiments/<experiment_id>")
def api_get_experiment(experiment_id: str):
    """Return a single experiment as JSON."""
    experiment = ExperimentService.get_by_id(experiment_id)
    if not experiment:
        return jsonify({"error": "Not found"}), 404
    return jsonify(_as_dict(experiment))


@api_bp.route("/experiments/<experiment_id>/results")
def api_get_experiment_results(experiment_id: str):
    """Return the results payload of an experiment."""
    experiment = ExperimentService.get_by_id(experiment_id)
    if not experiment:
        return jsonify({"error": "Not found"}), 404
    results = _as_dict(experiment).get("results") or {}
    return jsonify(results)


# ---- Command palette search -----------------------------------------------


@api_bp.route("/search")
def api_search():
    """Fuzzy search across projects, proteins, and experiments for ⌘K."""
    q = (request.args.get("q") or "").strip().lower()
    if len(q) < 2:
        return jsonify({"results": []})

    results: list[dict] = []

    projects = ProjectService.list_active(page=1, per_page=50)
    for project in projects.items:
        pdata = _as_dict(project)
        name = (pdata.get("name") or "").lower()
        desc = (pdata.get("description") or "").lower()
        if q in name or q in desc:
            results.append({
                "type": "project",
                "title": pdata.get("name") or "Untitled project",
                "subtitle": "Project · " + (pdata.get("description") or "workspace")[:60],
                "url": f"/projects/{pdata.get('id')}",
                "icon": "📁",
            })

        proteins = ProteinService.list_by_project(pdata.get("id"), per_page=30)
        for protein in proteins.items:
            pr = _as_dict(protein)
            pname = (pr.get("name") or "").lower()
            if q in pname:
                results.append({
                    "type": "protein",
                    "title": pr.get("name") or "Protein",
                    "subtitle": f"Protein · {pdata.get('name', 'project')}",
                    "url": f"/projects/{pdata.get('id')}/proteins/{pr.get('id')}",
                    "icon": "🧬",
                })

        experiments = ExperimentService.list_by_project(pdata.get("id"), per_page=20)
        for exp in experiments.items:
            er = _as_dict(exp)
            ename = (er.get("name") or "").lower()
            if q in ename:
                results.append({
                    "type": "experiment",
                    "title": er.get("name") or "Experiment",
                    "subtitle": f"Experiment · {er.get('experiment_type', 'run')}",
                    "url": f"/projects/{pdata.get('id')}/experiments/{er.get('id')}",
                    "icon": "📊",
                })

    return jsonify({"results": results[:20]})
