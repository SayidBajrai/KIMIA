"""
kimia — AI-Powered Protein Research Platform
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A modern Flask application for kimia and protein engineering research.

This package provides the application factory pattern, registering
all blueprints, extensions, and configuration in a single callable.
"""

import os
from typing import Any

from dotenv import load_dotenv
from flask import Flask

from .config import Config


def create_app(config_class: type[Any] | None = None) -> Flask:
    """Application factory for the kimia platform.

    Creates and configures a Flask instance, initializes extensions,
    registers blueprints, and sets up application-level middleware.

    Parameters
    ----------
    config_class : type, optional
        A configuration class or object. Defaults to ``Config``.

    Returns
    -------
    Flask
        A fully configured Flask application instance.
    """
    # Load environment variables from .env file (if present)
    load_dotenv()

    app = Flask(
        __name__,
        instance_path=os.path.join(os.path.dirname(__file__), "..", "instance"),
        instance_relative_config=True,
        template_folder="app/templates",
        static_folder="app/static",
    )

    # --- Load configuration ------------------------------------------------
    app.config.from_object(config_class or Config)

    # Ensure the instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # --- Load domain models ------------------------------------------------
    with app.app_context():
        from .app.models import (  # noqa: F401
            Compound,
            Experiment,
            Project,
            Protein,
            Team,
        )

    # --- Register blueprints -----------------------------------------------
    from .app.routes.main import main_bp
    from .app.routes.projects import projects_bp
    from .app.routes.api import api_bp
    from .app.routes.ai_routes import ai_bp
    from .app.routes.protein_routes import protein_bp
    from .app.routes.analysis_routes import analysis_bp
    from .app.routes.design_routes import design_bp
    from .app.routes.viewer_routes import viewer_bp
    from .app.routes.simulation_routes import simulation_bp
    from .app.routes.export_routes import export_bp
    from .app.routes.batch_routes import batch_bp
    from .app.routes.visualization_routes import viz_bp
    from .app.routes.team_routes import team_bp
    from .app.routes.experiment_routes import experiment_bp
    from .app.routes.alphafold_routes import alphafold_bp
    from .app.routes.msa_routes import msa_bp
    from .app.routes.chemistry_routes import chemistry_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(projects_bp, url_prefix="/projects")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(ai_bp)
    app.register_blueprint(protein_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(design_bp)
    app.register_blueprint(viewer_bp)
    app.register_blueprint(simulation_bp)
    app.register_blueprint(export_bp)
    app.register_blueprint(batch_bp)
    app.register_blueprint(viz_bp)
    app.register_blueprint(team_bp)
    app.register_blueprint(experiment_bp)
    app.register_blueprint(alphafold_bp)
    app.register_blueprint(msa_bp)
    app.register_blueprint(chemistry_bp)

    # --- Register CLI commands ---------------------------------------------
    from .cli import register_commands

    register_commands(app)

    # --- Error handlers ----------------------------------------------------
    register_error_handlers(app)

    # --- Inject context processors -----------------------------------------
    @app.context_processor
    def inject_globals() -> dict[str, Any]:
        ai_model = "assistant"
        ai_configured = False
        ui_theme = "dark"
        try:
            from .app.services.settings_service import SettingsService

            settings = SettingsService.load(app)
            ai_model = settings.get("ai_model") or "assistant"
            ai_configured = bool(settings.get("ai_api_key"))
            ui_theme = SettingsService.get_theme(app)
        except Exception:
            pass
        return {
            "app_name": "KIMIA",
            "app_tagline": "AI-Powered Chemistry Research Platform",
            "app_version": Config.VERSION,
            "ai_model": ai_model,
            "ai_configured": ai_configured,
            "ui_theme": ui_theme,
        }

    # --- Register Jinja2 filters -------------------------------------------
    @app.template_filter("date_short")
    def date_short_filter(dt):
        """Format a datetime as YYYY-MM-DD."""
        if dt is None:
            return ""
        if isinstance(dt, str):
            # Handle ISO format strings from JSON storage
            return dt[:10]
        return dt.strftime("%Y-%m-%d")

    app.logger.info("kimia application created successfully.")
    return app


def register_error_handlers(app: Flask) -> None:
    """Attach friendly error page handlers to the application."""

    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template("errors/500.html"), 500

    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template("errors/403.html"), 403

