"""
Protein Blueprint
~~~~~~~~~~~~~~~~~

Routes for protein upload, listing, viewing, and deletion.
"""

import os
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from ..services import ProjectService, ProteinService
from ..services.protein_parser import ProteinParser

protein_bp = Blueprint("proteins", __name__, url_prefix="/projects/<project_id>/proteins")


@protein_bp.route("/")
def list_proteins(project_id: str):
    """List all proteins in a project."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    page = request.args.get("page", 1, type=int)
    pagination = ProteinService.list_by_project(project_id, page=page)
    return render_template(
        "proteins/list.html",
        project=project,
        proteins=pagination.items,
        pagination=pagination,
    )


@protein_bp.route("/upload", methods=["GET", "POST"])
def upload_protein(project_id: str):
    """Upload a molecular file (PDB, mmCIF, FASTA, etc.) and parse it."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please select a file to upload.", "error")
            return render_template("proteins/upload.html", project=project)

        if not ProteinService.is_allowed_file(file.filename):
            flash(f"File type not allowed. Accepted: PDB, mmCIF, FASTA, MOL2, SDF", "error")
            return render_template("proteins/upload.html", project=project)

        file_format = ProteinService.detect_format(file.filename)
        upload_dir = current_app.config.get("UPLOAD_FOLDER",
            os.path.join(current_app.instance_path, "uploads"))
        file_path = ProteinService.save_upload(file, upload_dir)

        if not name:
            name = os.path.splitext(file.filename)[0]

        extra = {}
        sequence = None
        try:
            if file_format in ("pdb", "mmcif", "fasta"):
                sequence = ProteinParser.extract_sequence(file_path, file_format or "pdb")
                if sequence:
                    extra["sequence"] = sequence
                    extra["sequence_length"] = len(sequence)
                    extra["molecular_weight"] = ProteinParser.estimate_molecular_weight(sequence)
        except Exception as exc:
            flash(f"File uploaded but could not parse sequence: {exc}", "info")

        protein = ProteinService.create(
            name=name,
            project_id=project_id,
            filename=file.filename,
            file_format=file_format or "unknown",
            file_path=file_path,
            **extra,
        )
        flash(f"Protein '{protein['name']}' uploaded successfully.", "success")
        return redirect(url_for("proteins.view_protein",
            project_id=project_id, protein_id=protein["id"]))

    return render_template("proteins/upload.html", project=project)


@protein_bp.route("/<protein_id>")
def view_protein(project_id: str, protein_id: str):
    """View a single protein with its metadata."""
    project = ProjectService.get_by_id(project_id)
    protein = ProteinService.get_by_id(protein_id)
    if not project or not protein:
        flash("Protein not found.", "error")
        return redirect(url_for("projects.list_projects"))
    return render_template("proteins/view.html", project=project, protein=protein)


@protein_bp.route("/<protein_id>/delete", methods=["POST"])
def delete_protein(project_id: str, protein_id: str):
    """Delete a protein and its file."""
    if ProteinService.delete(protein_id):
        flash("Protein deleted.", "info")
    else:
        flash("Protein not found.", "error")
    return redirect(url_for("proteins.list_proteins", project_id=project_id))
