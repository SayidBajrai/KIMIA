"""
Export Blueprint
~~~~~~~~~~~~~~~~

Export project data as JSON or CSV.
"""

import csv
import json
import io
from datetime import datetime
from flask import Blueprint, Response, flash, redirect, url_for
from flask_login import login_required

from ..services import ProjectService, SettingsService

export_bp = Blueprint("export", __name__, url_prefix="/export")


@export_bp.route("/<project_id>/json")
@login_required
def export_json(project_id: str):
    """Export a project and its data as JSON."""
    from flask import current_app

    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    settings = SettingsService.load(current_app._get_current_object())

    data = project.to_dict()
    data["proteins"] = [p.to_dict() for p in project.proteins.all()]

    if settings.get("export_include_experiments", True):
        data["experiments"] = [e.to_dict() for e in project.experiments.all()]

    json_str = json.dumps(data, indent=2, default=str)
    filename = f"{project.name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json"
    return Response(
        json_str,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@export_bp.route("/<project_id>/csv")
@login_required
def export_csv(project_id: str):
    """Export project proteins as CSV."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    proteins = project.proteins.all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Format", "Length", "MW", "Created"])
    for p in proteins:
        writer.writerow([
            p.name, p.file_format, p.sequence_length or "",
            p.molecular_weight or "", p.created_at.strftime("%Y-%m-%d"),
        ])

    filename = f"{project.name.replace(' ', '_')}_proteins_{datetime.now().strftime('%Y%m%d')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
