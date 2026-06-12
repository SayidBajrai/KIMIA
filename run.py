#!/usr/bin/env python3
"""
Molecular — AI-Powered Protein Research Platform

Entry point for development server.
Automatically initialises the database on first launch.

Usage
-----
    python run.py
    flask run
"""

import webbrowser
from threading import Timer

from molecular import create_app

app = create_app()


def open_browser() -> None:
    """Automatically open the default browser to the dashboard."""
    import webbrowser
    webbrowser.open_new("http://127.0.0.1:5111/")


if __name__ == "__main__":
    # Open browser after a short delay so the server is ready.
    from threading import Timer
    Timer(1.5, open_browser).start()
    app.run(debug=True, host="0.0.0.0", port=5111)
