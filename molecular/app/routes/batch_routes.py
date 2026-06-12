"""
Batch Upload Blueprint
~~~~~~~~~~~~~~~~~~~~~~

Multi-file protein upload with drag-and-drop support.
"""

import os
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..services import ProjectService, ProteinService
from ..services.protein_parser import ProteinParser

batch_bp = Blueprint("batch", __name__, url_prefix="/projects/<project_id>/batch")


@batch_bp.route("/", methods=["GET", "POST"])
@login_required
def batch_upload(project_id: str):
    """Upload multiple molecular files at once."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    if request.method == "POST":
        files = request.files.getlist("files")
        if not files or all(f.filename == "" for f in files):
            flash("Please select at least one file.", "error")
            return render_template("batch/upload.html", project=project)

        from flask import current_app

        upload_dir = current_app.config.get(
            "UPLOAD_FOLDER",
            os.path.join(current_app.instance_path, "uploads"),
        )

        uploaded = 0
        errors = 0
        for file in files:
            if file.filename == "":
                continue
            if not ProteinService.is_allowed_file(file.filename):
                errors += 1
                continue
            file_format = ProteinService.detect_format(file.filename)
            file_path = ProteinService.save_upload(file, upload_dir)
            name = os.path.splitext(file.filename)[0]

            extra = {}
            try:
                if file_format in ("pdb", "mmcif", "fasta"):
                    seq = ProteinParser.extract_sequence(file_path, file_format or "pdb")
                    if seq:
                        extra["sequence"] = seq
                        extra["sequence_length"] = len(seq)
                        extra["molecular_weight"] = ProteinParser.estimate_molecular_weight(seq)
            except Exception:
                pass

            ProteinService.create(
                name=name,
                project_id=project_id,
                filename=file.filename,
                file_format=file_format or "unknown",
                file_path=file_path,
                **extra,
            )
            uploaded += 1

        if uploaded:
            flash(f"{uploaded} protein(s) uploaded successfully.", "success")
        if errors:
            flash(f"{errors} file(s) skipped (invalid format).", "warning")
        return redirect(url_for("proteins.list_proteins", project_id=project_id))

    return render_template("batch/upload.html", project=project)
