"""
MSA Blueprint
~~~~~~~~~~~~~

Multiple Sequence Alignment viewer route.
"""

from flask import Blueprint, render_template

msa_bp = Blueprint("msa", __name__, url_prefix="/msa")


@msa_bp.route("/")
def msa_viewer():
    """Render the MSA viewer page."""
    return render_template("msa/index.html")
