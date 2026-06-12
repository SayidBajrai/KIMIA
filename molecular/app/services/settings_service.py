"""
Settings Service
~~~~~~~~~~~~~~~~

Manages user-configurable application settings stored as JSON in the
instance folder.  Sensitive values (API keys) are stored here rather
than in a database so they never end up in backups or version control.
"""

import json
import os
from pathlib import Path
from typing import Any

from flask import Flask


DEFAULT_SETTINGS: dict[str, Any] = {
    # ---- AI Provider -------------------------------------------------------
    "ai_provider": "deepseek",
    "ai_api_key": "",
    "ai_api_endpoint": "https://api.deepseek.com",
    "ai_model": "deepseek-chat",
    "ai_max_tokens": 2048,
    "ai_temperature": 0.7,
    "ai_system_prompt": (
        "You are Molecular AI, a helpful research assistant specialised in "
        "protein engineering, structural biology, and computational chemistry. "
        "Answer questions clearly and scientifically."
    ),
    # ---- Export ------------------------------------------------------------
    "export_include_experiments": True,
    "export_include_analyses": True,
    "export_format": "json",         # "json" | "csv"
}


class SettingsService:
    """Read and write user settings from a JSON file in the instance dir."""

    SETTINGS_FILENAME = "settings.json"

    @staticmethod
    def _get_path(app: Flask) -> Path:
        return Path(app.instance_path) / SettingsService.SETTINGS_FILENAME

    @staticmethod
    def load(app: Flask) -> dict[str, Any]:
        path = SettingsService._get_path(app)
        if not path.exists():
            return dict(DEFAULT_SETTINGS)
        try:
            with open(path, "r", encoding="utf-8") as f:
                stored = json.load(f)
            merged = dict(DEFAULT_SETTINGS)
            merged.update(stored)
            return merged
        except (json.JSONDecodeError, OSError):
            return dict(DEFAULT_SETTINGS)

    @staticmethod
    def save(app: Flask, updates: dict[str, Any]) -> dict[str, Any]:
        current = SettingsService.load(app)
        current.update(updates)
        path = SettingsService._get_path(app)
        os.makedirs(path.parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(current, f, indent=2, ensure_ascii=False)
        return current

    @staticmethod
    def get_api_key(app: Flask) -> str:
        return SettingsService.load(app).get("ai_api_key", "")

    @staticmethod
    def get_system_prompt(app: Flask) -> str:
        return SettingsService.load(app).get(
            "ai_system_prompt", DEFAULT_SETTINGS["ai_system_prompt"]
        )
