"""
Projects Blueprint
~~~~~~~~~~~~~~~~~~

CRUD routes for research projects.
"""

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..services import ProjectService
from ..services.protein_service import ProteinService
from ..services.experiment_service import ExperimentService

projects_bp = Blueprint("projects", __name__, template_folder="../templates")


@projects_bp.route("/")
def list_projects():
    """Display a paginated list of projects."""
    page = request.args.get("page", 1, type=int)
    query = request.args.get("q", "")
    pagination = ProjectService.list_active(page=page)
    return render_template(
        "projects/list.html",
        projects=pagination.items,
        pagination=pagination,
        query=query,
    )


@projects_bp.route("/new", methods=["GET", "POST"])
def create_project():
    """Create a new project."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if not name:
            flash("Project name is required.", "error")
            return render_template("projects/create.html")
        project = ProjectService.create(name=name, description=description)
        flash(f"Project '{project['name']}' created.", "success")
        return redirect(url_for("projects.view_project", project_id=project["id"]))
    return render_template("projects/create.html")


@projects_bp.route("/<project_id>")
def view_project(project_id: str):
    """View a single project and its proteins / experiments."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    proteins = ProteinService.list_by_project(project_id, page=1, per_page=5)
    experiments = ExperimentService.list_by_project(project_id, page=1, per_page=10)
    return render_template(
        "projects/view.html",
        project=project,
        proteins=proteins.items,
        experiments=experiments.items,
    )


@projects_bp.route("/<project_id>/edit", methods=["GET", "POST"])
def edit_project(project_id: str):
    """Edit an existing project."""
    project = ProjectService.get_by_id(project_id)
    if not project:
        flash("Project not found.", "error")
        return redirect(url_for("projects.list_projects"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if name:
            ProjectService.update(project_id, name=name, description=description)
            flash("Project updated.", "success")
        return redirect(url_for("projects.view_project", project_id=project_id))
    return render_template("projects/edit.html", project=project)


@projects_bp.route("/<project_id>/archive", methods=["POST"])
def archive_project(project_id: str):
    """Archive (soft-delete) a project."""
    if ProjectService.archive(project_id):
        flash("Project archived.", "info")
    else:
        flash("Project not found.", "error")
    return redirect(url_for("projects.list_projects"))


@projects_bp.route("/<project_id>/delete", methods=["POST"])
def delete_project(project_id: str):
    """Permanently delete a project."""
    if ProjectService.delete(project_id):
        flash("Project permanently deleted.", "info")
    else:
        flash("Project not found.", "error")
    return redirect(url_for("projects.list_projects"))
