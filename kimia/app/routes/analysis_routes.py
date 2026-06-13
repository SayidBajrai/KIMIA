"""
Analysis Blueprint
~~~~~~~~~~~~~~~~~~

Routes for protein sequence and structural analysis.
"""

import json
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..services import ProjectService, ProteinService
from ..services.analysis_service import AnalysisService

analysis_bp = Blueprint("analysis", __name__, url_prefix="/projects/<project_id>/analysis")


@analysis_bp.route("/")
def analysis_index(project_id: str):
    """Show analysis dashboard for a project."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    proteins = ProteinService.list_by_project(project_id, per_page=100).items
    return render_template("analysis/index.html", project=project, proteins=proteins)


@analysis_bp.route("/<protein_id>")
def analyze_protein(project_id: str, protein_id: str):
    """Run full analysis on a protein and show results."""
    project = ProjectService.get_by_id(project_id)
    protein = ProteinService.get_by_id(protein_id)
    if not project or not protein:
        flash("Protein not found.", "error")
        return redirect(url_for("projects.list_projects"))

    if not protein.sequence:
        flash("This protein has no sequence data to analyse.", "warning")
        return render_template("analysis/index.html", project=project,
            proteins=ProteinService.list_by_project(project_id, per_page=100).items)

    results = AnalysisService.full_analysis(protein.sequence)
    return render_template("analysis/results.html",
        project=project, protein=protein, results=results)


@analysis_bp.route("/<protein_id>/data")
def analysis_data(project_id: str, protein_id: str):
    """Return analysis results as JSON (for charts)."""
    from flask import jsonify
    protein = ProteinService.get_by_id(protein_id)
    if not protein or not protein.sequence:
        return jsonify({"error": "Not found or no sequence"}), 404
    results = AnalysisService.full_analysis(protein.sequence)
    return jsonify(results)
