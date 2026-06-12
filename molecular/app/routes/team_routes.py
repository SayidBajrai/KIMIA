"""
Team Blueprint
~~~~~~~~~~~~~~

Team management routes.

Uses :class:`~molecular.app.services.storage_service.StorageService`
for team persistence instead of SQLAlchemy.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, current_user

from ..models import Team, User
from ..services.storage_service import StorageService

team_bp = Blueprint("teams", __name__, url_prefix="/teams")


@team_bp.route("/")
@login_required
def list_teams():
    """List teams where the current user is owner or member."""
    all_teams = StorageService.list(Team.ENTITY_TYPE)
    my_teams = [
        t for t in all_teams
        if t.get("owner_id") == current_user.id
        or current_user.id in t.get("member_ids", [])
    ]
    return render_template("teams/list.html", teams=my_teams)


@team_bp.route("/new", methods=["GET", "POST"])
@login_required
def create_team():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Team name is required.", "error")
            return render_template("teams/create.html")
        team = Team(
            name=name,
            description=request.form.get("description", ""),
            owner_id=current_user.id,
            member_ids=[current_user.id],
        )
        StorageService.create(Team.ENTITY_TYPE, team.to_dict())
        flash(f"Team '{name}' created.", "success")
        return redirect(url_for("teams.list_teams"))
    return render_template("teams/create.html")


@team_bp.route("/<team_id>/members", methods=["POST"])
@login_required
def add_member(team_id: str):
    team_data = StorageService.get(Team.ENTITY_TYPE, team_id)
    if not team_data or team_data.get("owner_id") != current_user.id:
        flash("Not authorized.", "error")
        return redirect(url_for("teams.list_teams"))

    email = request.form.get("email", "").strip().lower()
    users = StorageService.query(User.ENTITY_TYPE, email=email)
    if not users:
        flash("User not found with that email.", "error")
        return redirect(url_for("teams.list_teams"))

    user_data = users[0]
    member_ids = team_data.get("member_ids", [])
    if user_data["id"] in member_ids:
        flash("User is already a member.", "info")
    else:
        member_ids.append(user_data["id"])
        StorageService.update(Team.ENTITY_TYPE, team_id, {"member_ids": member_ids})
        flash(f"{user_data['username']} added to team.", "success")
    return redirect(url_for("teams.list_teams"))
