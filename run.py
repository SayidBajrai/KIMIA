#!/usr/bin/env python3
"""
KIMIA — AI-Powered Chemistry Research Platform

Entry point for development server.

Usage
-----
    python run.py
    flask run
"""

import webbrowser

from kimia import create_app
from kimia.app.services.settings_service import SettingsService

app = create_app()


def open_browser(port: int) -> None:
    """Automatically open the default browser to the dashboard."""
    webbrowser.open_new(f"http://127.0.0.1:{port}/")


if __name__ == "__main__":
    port = SettingsService.get_port(app)
    # Timer(1.5, lambda: open_browser(port)).start()
    app.run(debug=True, host="0.0.0.0", port=port)
