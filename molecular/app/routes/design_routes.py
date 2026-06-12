"""
Design Blueprint
~~~~~~~~~~~~~~~~

Routes for protein engineering / mutation design tools.
"""

import json
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..services import ProjectService, ProteinService
from ..protein_engineering import ProteinDesigner

design_bp = Blueprint("design", __name__, url_prefix="/projects/<project_id>/design")


@design_bp.route("/")
def design_index(project_id: str):
    """Show the protein design workspace for a project."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    proteins = ProteinService.list_by_project(project_id, per_page=100).items
    return render_template("design/index.html", project=project, proteins=proteins)


@design_bp.route("/mutate", methods=["POST"])
def mutate_protein(project_id: str):
    """Apply a point mutation to a protein sequence and display the result."""
    protein_id = request.form.get("protein_id", "")
    position = request.form.get("position", "").strip()
    new_residue = request.form.get("new_residue", "").strip().upper()

    project = ProjectService.get_by_id(project_id)
    protein = ProteinService.get_by_id(protein_id)

    if not project or not protein:
        flash("Protein not found.", "error")
        return redirect(url_for("projects.list_projects"))
    sequence = protein.get("sequence")
    if not sequence:
        flash("Protein has no sequence to mutate.", "error")
        return redirect(url_for("design.design_index", project_id=project_id))
    if not position.isdigit():
        flash("Position must be a number.", "error")
        return redirect(url_for("design.design_index", project_id=project_id))

    pos = int(position) - 1  # Convert to 0-indexed
    if pos < 0 or pos >= len(sequence):
        flash(f"Position {position} is out of range (1-{len(sequence)}).", "error")
        return redirect(url_for("design.design_index", project_id=project_id))

    original = sequence[pos]
    if new_residue not in ProteinDesigner.AMINO_ACIDS:
        flash(f"Invalid residue '{new_residue}'. Use standard 1-letter codes.", "error")
        return redirect(url_for("design.design_index", project_id=project_id))

    mutated = ProteinDesigner.mutate(sequence, pos, new_residue)
    impact = ProteinDesigner.estimate_mutation_impact(sequence, mutated)

    result = {
        "protein_name": protein.get("name"),
        "position": position,
        "original": original,
        "mutant": new_residue,
        "mutated_sequence": mutated,
        "impact": impact,
    }
    return render_template("design/result.html",
        project=project, protein=protein, result=result)


@design_bp.route("/variants", methods=["POST"])
def generate_variants(project_id: str):
    """Generate all single-point variants at given positions."""
    protein_id = request.form.get("protein_id", "")
    positions_str = request.form.get("positions", "").strip()

    project = ProjectService.get_by_id(project_id)
    protein = ProteinService.get_by_id(protein_id)

    if not project or not protein:
        flash("Protein not found.", "error")
        return redirect(url_for("projects.list_projects"))
    sequence = protein.get("sequence")
    if not sequence:
        flash("Protein has no sequence.", "error")
        return redirect(url_for("design.design_index", project_id=project_id))

    try:
        positions = [int(p.strip()) - 1 for p in positions_str.split(",") if p.strip().isdigit()]
    except ValueError:
        flash("Invalid positions format. Use comma-separated numbers.", "error")
        return redirect(url_for("design.design_index", project_id=project_id))

    if not positions:
        flash("No valid positions provided.", "error")
        return redirect(url_for("design.design_index", project_id=project_id))

    variants = ProteinDesigner.generate_variants(sequence, positions)
    return render_template("design/variants.html",
        project=project, protein=protein, variants=variants, positions=positions)
