"""
AlphaFold Blueprint
~~~~~~~~~~~~~~~~~~~

Placeholder routes for AlphaFold structure prediction integration.
"""

from flask import Blueprint, flash, jsonify, render_template, request

alphafold_bp = Blueprint("alphafold", __name__, url_prefix="/alphafold")


@alphafold_bp.route("/")
def alphafold_index():
    return render_template("alphafold/index.html")


@alphafold_bp.route("/predict", methods=["POST"])
def predict():
    sequence = request.form.get("sequence", "").strip()
    if not sequence or len(sequence) < 10:
        flash("Please provide a valid sequence (min 10 aa).", "error")
        return render_template("alphafold/index.html")
    flash("AlphaFold prediction is a placeholder. Install AlphaFold to run predictions.", "info")
    return render_template("alphafold/index.html", sequence=sequence)
