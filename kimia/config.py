"""
Application Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~

Centralized configuration management following the Twelve-Factor App
methodology.  Sensitive values are read from environment variables with
sensible defaults for local development.
"""

import os
from pathlib import Path
from datetime import timedelta
from flask import Flask


class Config:
    """Base configuration shared across all environments."""

    # ------------------------------------------------------------------ App
    VERSION: str = "0.1.0"
    SECRET_KEY: str = os.environ.get(
        "MOLECULAR_SECRET_KEY", "dev-secret-change-in-production"
    )
    DEBUG: bool = os.environ.get("MOLECULAR_DEBUG", "true").lower() == "true"
    TESTING: bool = False

    # ---------------------------------------------------------------- Paths
    BASE_DIR: Path = Path(__file__).resolve().parent
    INSTANCE_DIR: Path = BASE_DIR.parent / "instance"

    # ------------------------------------------------------------- Uploads
    UPLOAD_FOLDER: str = str(INSTANCE_DIR / "uploads")
    MAX_CONTENT_LENGTH: int = 500 * 1024 * 1024  # 500 MB
    ALLOWED_EXTENSIONS: set[str] = {
        "pdb",
        "mmcif",
        "cif",
        "fasta",
        "fa",
        "mol2",
        "sdf",
    }

    # ---------------------------------------------------------- Session
    PERMANENT_SESSION_LIFETIME: timedelta = timedelta(days=7)

    # ------------------------------------------------------------- Themes
    THEME_COOKIE_NAME: str = "molecular_theme"
    THEME_COOKIE_MAX_AGE: int = 365 * 24 * 3600  # 1 year


class DevelopmentConfig(Config):
    """Configuration for local development."""

    DEBUG = True


class ProductionConfig(Config):
    """Configuration for production deployments.

    Expects the following environment variables to be set:

    * ``MOLECULAR_SECRET_KEY``
    """

    DEBUG = False
    TESTING = False

    @property
    def SECRET_KEY(self) -> str:
        key = os.environ.get("MOLECULAR_SECRET_KEY")
        if not key:
            raise RuntimeError("MOLECULAR_SECRET_KEY must be set in production.")
        return key


class TestingConfig(Config):
    """Configuration for automated tests."""

    TESTING = True
    DEBUG = True
