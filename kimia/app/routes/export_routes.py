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

from ..services import ProjectService, SettingsService
from ..services.protein_service import ProteinService
from ..services.experiment_service import ExperimentService

export_bp = Blueprint("export", __name__, url_prefix="/export")


def _as_dict(obj):
    """Coerce a service result (dict or model object) to a plain dict."""
    if obj is None:
        return None
    return obj if isinstance(obj, dict) else obj.to_dict()


@export_bp.route("/<project_id>/json")
def export_json(project_id: str):
    """Export a project and its data as JSON."""
    from flask import current_app

    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    settings = SettingsService.load(current_app._get_current_object())

    data = _as_dict(project)
    proteins = ProteinService.list_by_project(project_id, per_page=10_000)
    data["proteins"] = [_as_dict(p) for p in proteins.items]

    if settings.get("export_include_experiments", True):
        experiments = ExperimentService.list_by_project(project_id, per_page=10_000)
        data["experiments"] = [_as_dict(e) for e in experiments.items]

    json_str = json.dumps(data, indent=2, default=str)
    filename = f"{data['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json"
    return Response(
        json_str,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@export_bp.route("/<project_id>/csv")
def export_csv(project_id: str):
    """Export project proteins as CSV."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))

    project = _as_dict(project)
    proteins = ProteinService.list_by_project(project_id, per_page=10_000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Format", "Length", "MW", "Created"])
    for p in proteins.items:
        p = _as_dict(p)
        writer.writerow([
            p.get("name", ""),
            p.get("file_format", ""),
            p.get("sequence_length") or "",
            p.get("molecular_weight") or "",
            str(p.get("created_at", ""))[:10],
        ])

    filename = f"{project['name'].replace(' ', '_')}_proteins_{datetime.now().strftime('%Y%m%d')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
