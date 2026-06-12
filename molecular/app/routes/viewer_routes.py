"""
Viewer Blueprint
~~~~~~~~~~~~~~~~

Routes for the 3D molecular viewer using NGL Viewer (CDN).
"""

import os
from flask import Blueprint, jsonify, render_template, request, abort

from ..services import ProjectService, ProteinService

viewer_bp = Blueprint("viewer", __name__, url_prefix="/viewer")


@viewer_bp.route("/")
def viewer_index():
    """Show the 3D viewer page with a protein selector."""
    return render_template("viewer/viewer.html", protein=None)


@viewer_bp.route("/<project_id>/<protein_id>")
def view_protein_3d(project_id: str, protein_id: str):
    """View a protein in 3D using NGL Viewer."""
    project = ProjectService.get_by_id(project_id)
    protein = ProteinService.get_by_id(protein_id)

    if not project or not protein:
        abort(404)

    # Determine the best file format for NGL Viewer
    pdb_path = None
    file_path = protein.get("file_path")
    if file_path and os.path.isfile(file_path):
        pdb_path = file_path

    return render_template(
        "viewer/viewer.html",
        project=project,
        protein=protein,
        pdb_path=pdb_path,
    )


@viewer_bp.route("/api/data/<protein_id>")
def protein_structure_data(protein_id: str):
    """Return the PDB/mmCIF file contents for the NGL Viewer to load."""
    protein = ProteinService.get_by_id(protein_id)
    filepath = protein.get("file_path") if protein else None
    if not protein or not filepath:
        return jsonify({"error": "No structure file found"}), 404
    if not os.path.isfile(filepath):
        return jsonify({"error": "File not found on disk"}), 404

    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    ext = os.path.splitext(filepath)[1].lower()
    return jsonify({
        "format": ext.lstrip("."),
        "name": protein.get("name"),
        "data": content,
    })
