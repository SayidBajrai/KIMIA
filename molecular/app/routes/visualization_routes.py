"""
Visualization Blueprint
~~~~~~~~~~~~~~~~~~~~~~~

Routes for interactive data visualization using Plotly.
"""

from flask import Blueprint, render_template

viz_bp = Blueprint("visualization", __name__, url_prefix="/visualization")


@viz_bp.route("/")
def visualization_index():
    """Render the Plotly data visualization page."""
    return render_template("visualization/index.html")
