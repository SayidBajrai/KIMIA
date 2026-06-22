"""
Main Blueprint
~~~~~~~~~~~~~~

Serves the dashboard landing page, settings page (with POST handler),
and top-level UI routes.
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from ..services import SettingsService
from ..services.storage_service import StorageService
from ..services.project_service import ProjectService
from ..models import Experiment, Protein

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    """Render the main dashboard with live stats and recent projects."""
    active = ProjectService.list_active(page=1, per_page=5)
    stats = {
        "projects": active.total,
        "proteins": StorageService.count(Protein.ENTITY_TYPE),
        "experiments": StorageService.count(Experiment.ENTITY_TYPE),
        "analyses": StorageService.count(
            Experiment.ENTITY_TYPE, experiment_type="analysis"
        ),
    }
    return render_template(
        "dashboard.html",
        stats=stats,
        recent_projects=active.items,
    )


@main_bp.route("/about")
def about():
    """Render the about / version page."""
    return render_template("about.html")


@main_bp.route("/settings", methods=["GET", "POST"])
def settings():
    """Render the settings page and handle form submissions."""
    from flask import current_app

    if request.method == "POST":
        theme = request.form.get("theme", "dark")
        updates = {
            "ai_provider": request.form.get("ai_provider", "deepseek"),
            "ai_api_key": request.form.get("ai_api_key", ""),
            "ai_api_endpoint": request.form.get("ai_api_endpoint", "https://api.deepseek.com").rstrip("/"),
            "ai_model": request.form.get("ai_model", "deepseek-chat"),
            "ai_max_tokens": int(request.form.get("ai_max_tokens", 2048)),
            "ai_temperature": float(request.form.get("ai_temperature", 0.7)),
            "ai_system_prompt": request.form.get("ai_system_prompt", ""),
        }
        SettingsService.save(current_app._get_current_object(), updates)
        SettingsService.set_theme(current_app._get_current_object(), theme)
        flash("Settings saved successfully.", "success")
        return redirect(url_for("main.settings"))

    settings_data = SettingsService.load(current_app._get_current_object())
    return render_template("settings.html", settings=settings_data)


@main_bp.route("/api/theme", methods=["POST"])
def set_theme_api():
    """Persist dark/light theme to instance/settings.json."""
    from flask import current_app

    data = request.get_json(silent=True) or {}
    theme = SettingsService.set_theme(
        current_app._get_current_object(),
        data.get("theme", ""),
    )
    return jsonify({"theme": theme})
