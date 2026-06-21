"""
Team Blueprint
~~~~~~~~~~~~~~

Team management routes.

Uses :class:`~kimia.app.services.storage_service.StorageService`
for team persistence.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..models import Team
from ..services.storage_service import StorageService

team_bp = Blueprint("teams", __name__, url_prefix="/teams")


@team_bp.route("/")
def list_teams():
    """List all research teams."""
    teams = StorageService.list(Team.ENTITY_TYPE)
    return render_template("teams/list.html", teams=teams)


@team_bp.route("/new", methods=["GET", "POST"])
def create_team():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Team name is required.", "error")
            return render_template("teams/create.html")
        team = Team(
            name=name,
            description=request.form.get("description", ""),
        )
        StorageService.create(Team.ENTITY_TYPE, team.to_dict())
        flash(f"Team '{name}' created.", "success")
        return redirect(url_for("teams.list_teams"))
    return render_template("teams/create.html")


@team_bp.route("/<team_id>/members", methods=["POST"])
def add_member(team_id: str):
    team_data = StorageService.get(Team.ENTITY_TYPE, team_id)
    if not team_data:
        flash("Team not found.", "error")
        return redirect(url_for("teams.list_teams"))

    name = request.form.get("name", "").strip()
    if not name:
        flash("Member name is required.", "error")
        return redirect(url_for("teams.list_teams"))

    member_ids = team_data.get("member_ids", [])
    if name in member_ids:
        flash("Member is already on the team.", "info")
    else:
        member_ids.append(name)
        StorageService.update(Team.ENTITY_TYPE, team_id, {"member_ids": member_ids})
        flash(f"{name} added to team.", "success")
    return redirect(url_for("teams.list_teams"))
