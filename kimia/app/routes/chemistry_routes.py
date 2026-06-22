"""
Chemistry Blueprint
~~~~~~~~~~~~~~~~~~~~~

Routes for small-molecule cheminformatics. Stub pages render in the IDE shell
when RDKit-backed services are not yet wired in this workspace.
"""

from flask import Blueprint, render_template

chemistry_bp = Blueprint("chemistry", __name__, url_prefix="/chemistry")


def _stub(page: str, title: str):
    return render_template(
        "chemistry/stub.html",
        page=page,
        page_title=title,
    )


@chemistry_bp.route("/properties")
def properties_page():
    return _stub("properties", "Molecular Properties")


@chemistry_bp.route("/compounds")
def list_compounds():
    return _stub("compounds", "Compound Library")


@chemistry_bp.route("/pubchem")
def pubchem_page():
    return _stub("pubchem", "PubChem Import")


@chemistry_bp.route("/predict")
def predict_page():
    return _stub("predict", "AI Chemistry Lab")


@chemistry_bp.route("/space")
def space_page():
    return _stub("space", "Chemical Space")


@chemistry_bp.route("/chembl")
def chembl_page():
    return _stub("chembl", "ChEMBL Bioactivity")
