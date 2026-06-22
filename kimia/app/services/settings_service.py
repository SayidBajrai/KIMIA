"""
Settings Service
~~~~~~~~~~~~~~~~

Manages user-configurable application settings stored as JSON in the
instance folder.  Sensitive values (API keys) are stored locally and
never end up in version control.
"""

import json
import os
from pathlib import Path
from typing import Any

from flask import Flask


VALID_THEMES = frozenset({"dark", "light"})

DEFAULT_SETTINGS: dict[str, Any] = {
    # ---- Server ------------------------------------------------------------
    "port": 5000,
    # ---- Appearance --------------------------------------------------------
    "theme": "dark",  # "dark" | "light"
    # ---- AI Provider -------------------------------------------------------
    "ai_provider": "deepseek",
    "ai_api_key": "",
    "ai_api_endpoint": "https://api.deepseek.com",
    "ai_model": "deepseek-chat",
    "ai_max_tokens": 2048,
    "ai_temperature": 0.7,
    "ai_system_prompt": (
        "You are kimia AI, a helpful research assistant specialised in "
        "protein engineering, structural biology, and computational chemistry. "
        "Answer questions clearly and scientifically."
    ),
    # ---- Export ------------------------------------------------------------
    "export_include_experiments": True,
    "export_include_analyses": True,
    "export_format": "json",         # "json" | "csv"
}

# Keys stored in settings.json but not merged into the active runtime config.
_META_KEYS = frozenset({"ai_profiles", "active_ai_profile"})


class SettingsService:
    """Read and write user settings from a JSON file in the instance dir."""

    SETTINGS_FILENAME = "settings.json"

    @staticmethod
    def _get_path(app: Flask) -> Path:
        return Path(app.instance_path) / SettingsService.SETTINGS_FILENAME

    @staticmethod
    def _read_raw(app: Flask) -> dict[str, Any]:
        path = SettingsService._get_path(app)
        if not path.exists():
            return {}
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}

    @staticmethod
    def _resolve(raw: dict[str, Any]) -> dict[str, Any]:
        merged = dict(DEFAULT_SETTINGS)
        for key, value in raw.items():
            if key.startswith("_") or key in _META_KEYS:
                continue
            merged[key] = value

        profile_key = raw.get("active_ai_profile")
        profiles = raw.get("ai_profiles", {})
        if profile_key and profile_key in profiles:
            profile = profiles[profile_key]
            merged["ai_provider"] = profile.get("provider", merged["ai_provider"])
            merged["ai_model"] = profile.get("model", merged["ai_model"])
            merged["ai_api_endpoint"] = profile.get(
                "api_endpoint", merged["ai_api_endpoint"]
            )
            if profile.get("api_key"):
                merged["ai_api_key"] = profile["api_key"]
            if profile.get("max_tokens"):
                merged["ai_max_tokens"] = profile["max_tokens"]
            if profile.get("temperature") is not None:
                merged["ai_temperature"] = profile["temperature"]

        return merged

    @staticmethod
    def load(app: Flask) -> dict[str, Any]:
        return SettingsService._resolve(SettingsService._read_raw(app))

    @staticmethod
    def save(app: Flask, updates: dict[str, Any]) -> dict[str, Any]:
        raw = SettingsService._read_raw(app)
        if not raw:
            raw = dict(DEFAULT_SETTINGS)

        for key, value in updates.items():
            if key not in _META_KEYS:
                raw[key] = value

        profile_key = raw.get("active_ai_profile")
        if profile_key and "ai_api_key" in updates:
            profiles = raw.setdefault("ai_profiles", {})
            if profile_key in profiles:
                profiles[profile_key]["api_key"] = updates["ai_api_key"]

        path = SettingsService._get_path(app)
        os.makedirs(path.parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(raw, f, indent=2, ensure_ascii=False)
        return SettingsService._resolve(raw)

    @staticmethod
    def get_api_key(app: Flask) -> str:
        return SettingsService.load(app).get("ai_api_key", "")

    @staticmethod
    def get_system_prompt(app: Flask) -> str:
        return SettingsService.load(app).get(
            "ai_system_prompt", DEFAULT_SETTINGS["ai_system_prompt"]
        )

    @staticmethod
    def get_theme(app: Flask) -> str:
        """Return the UI theme (``dark`` or ``light``)."""
        value = str(SettingsService.load(app).get("theme", DEFAULT_SETTINGS["theme"])).lower()
        return value if value in VALID_THEMES else DEFAULT_SETTINGS["theme"]

    @staticmethod
    def set_theme(app: Flask, theme: str) -> str:
        """Persist the UI theme and return the normalised value."""
        normalised = theme.lower() if theme.lower() in VALID_THEMES else DEFAULT_SETTINGS["theme"]
        SettingsService.save(app, {"theme": normalised})
        return normalised

    @staticmethod
    def get_port(app: Flask) -> int:
        """Return the configured HTTP port (1–65535), defaulting to 5000."""
        value = SettingsService.load(app).get("port", DEFAULT_SETTINGS["port"])
        try:
            port = int(value)
        except (TypeError, ValueError):
            return DEFAULT_SETTINGS["port"]
        if 1 <= port <= 65535:
            return port
        return DEFAULT_SETTINGS["port"]
