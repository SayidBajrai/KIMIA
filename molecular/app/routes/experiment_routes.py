"""
Experiment Blueprint
~~~~~~~~~~~~~~~~~~~~

Routes for experiment lifecycle management.
"""

import json
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..services import ProjectService, ExperimentService

experiment_bp = Blueprint("experiments", __name__, url_prefix="/projects/<project_id>/experiments")


@experiment_bp.route("/")
@login_required
def list_experiments(project_id: str):
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    pagination = ExperimentService.list_by_project(project_id)
    return render_template("experiments/list.html", project=project, experiments=pagination.items, pagination=pagination)


@experiment_bp.route("/new", methods=["GET", "POST"])
@login_required
def create_experiment(project_id: str):
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        exp_type = request.form.get("experiment_type", "analysis")
        description = request.form.get("description", "")
        if not name:
            flash("Experiment name is required.", "error")
            return render_template("experiments/create.html", project=project)
        exp = ExperimentService.create(name=name, project_id=project_id, experiment_type=exp_type, description=description)
        flash(f"Experiment '{name}' created.", "success")
        return redirect(url_for("experiments.view_experiment", project_id=project_id, experiment_id=exp["id"]))
    return render_template("experiments/create.html", project=project)


@experiment_bp.route("/<experiment_id>")
@login_required
def view_experiment(project_id: str, experiment_id: str):
    project = ProjectService.get_by_id(project_id)
    experiment = ExperimentService.get_by_id(experiment_id)
    if not project or not experiment:
        flash("Experiment not found.", "error")
        return redirect(url_for("projects.list_projects"))
    return render_template("experiments/view.html", project=project, experiment=experiment)


@experiment_bp.route("/<experiment_id>/run", methods=["POST"])
@login_required
def run_experiment(project_id: str, experiment_id: str):
    exp = ExperimentService.update_status(experiment_id, "running", progress=0.0)
    if not exp:
        flash("Experiment not found.", "error")
        return redirect(url_for("projects.list_projects"))
    # Simulate progress updates
    import threading
    def simulate(exp_id):
        import time
        for i in range(0, 101, 10):
            time.sleep(0.3)
            ExperimentService.update_status(exp_id, "running", progress=float(i))
        if exp_id:
            ExperimentService.update_status(exp_id, "completed", progress=100.0)
    threading.Thread(target=simulate, args=(experiment_id,), daemon=True).start()
    flash("Experiment started.", "success")
    return redirect(url_for("experiments.view_experiment", project_id=project_id, experiment_id=experiment_id))


@experiment_bp.route("/<experiment_id>/delete", methods=["POST"])
@login_required
def delete_experiment(project_id: str, experiment_id: str):
    if ExperimentService.delete(experiment_id):
        flash("Experiment deleted.", "info")
    else:
        flash("Experiment not found.", "error")
    return redirect(url_for("experiments.list_experiments", project_id=project_id))
