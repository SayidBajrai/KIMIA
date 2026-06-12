"""
Flask CLI Commands
~~~~~~~~~~~~~~~~~~

Custom ``flask`` sub-commands registered via the application factory.
"""

import click
from flask import Flask


def register_commands(app: Flask) -> None:
    """Attach all CLI commands to the *app*."""

    @app.cli.command("list-routes")
    def list_routes():
        """Print all registered URL routes."""
        for rule in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
            methods = ",".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
            click.echo(f"{methods:8s} {rule.rule}  ->  {rule.endpoint}")
