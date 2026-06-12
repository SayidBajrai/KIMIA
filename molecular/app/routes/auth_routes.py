"""
Auth Blueprint
~~~~~~~~~~~~~~

User registration, login, logout, and profile management.

Uses :class:`~molecular.app.services.storage_service.StorageService`
for user persistence instead of SQLAlchemy.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user

from ..models import User
from ..services.storage_service import StorageService

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
login_manager = LoginManager()
login_manager.login_view = "auth.login"


@login_manager.user_loader
def load_user(user_id: str):
    """Load a user from JSON storage by ID."""
    data = StorageService.get(User.ENTITY_TYPE, user_id)
    if data is None:
        return None
    return User.from_dict(data)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not email or not username or not password:
            flash("All fields are required.", "error")
            return render_template("auth/register.html")
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("auth/register.html")
        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("auth/register.html")

        # Check for existing user by email
        existing = StorageService.query(User.ENTITY_TYPE, email=email)
        if existing:
            flash("Email already registered.", "error")
            return render_template("auth/register.html")

        # Check for existing user by username
        existing = StorageService.query(User.ENTITY_TYPE, username=username)
        if existing:
            flash("Username already taken.", "error")
            return render_template("auth/register.html")

        user = User(email=email, username=username)
        user.set_password(password)
        saved = StorageService.create(User.ENTITY_TYPE, user.to_dict())
        user.id = saved["id"]

        login_user(user)
        flash(f"Welcome, {username}!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        users = StorageService.query(User.ENTITY_TYPE, email=email)
        if not users:
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html")

        user_data = users[0]
        user = User.from_dict(user_data)

        if not user.check_password(password):
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html")

        login_user(user, remember=True)
        # Update last_login
        from datetime import datetime, timezone
        StorageService.update(
            User.ENTITY_TYPE,
            user.id,
            {"last_login": datetime.now(timezone.utc).isoformat()},
        )
        flash(f"Welcome back, {user.username}!", "success")
        return redirect(url_for("main.dashboard"))
    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile")
@login_required
def profile():
    return render_template("auth/profile.html", user=current_user)
