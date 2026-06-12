"""
File Utilities
~~~~~~~~~~~~~~

Helpers for file handling, format detection, and path safety.
"""

import os

ALLOWED_FORMATS: dict[str, str] = {
    ".pdb": "pdb",
    ".mmcif": "mmcif",
    ".cif": "mmcif",
    ".fasta": "fasta",
    ".fa": "fasta",
    ".mol2": "mol2",
    ".sdf": "sdf",
}


def allowed_file(filename: str, allowed_extensions: set[str] | None = None) -> bool:
    """Check whether *filename* has an allowed molecular file extension.

    Parameters
    ----------
    filename : str
        The uploaded file name.
    allowed_extensions : set[str], optional
        Set of allowed extensions (without dot).  Defaults to the standard
        molecular biology formats.

    Returns
    -------
    bool
    """
    if allowed_extensions is None:
        allowed_extensions = set(ALLOWED_FORMATS.values())
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in allowed_extensions
    )


def detect_file_format(filename: str) -> str | None:
    """Detect the file format from the extension.

    Returns a short identifier (``pdb``, ``mmcif``, ``fasta``, etc.) or
    ``None`` if the format is unknown.
    """
    _, ext = os.path.splitext(filename)
    return ALLOWED_FORMATS.get(ext.lower())


def ensure_dir(path: str) -> str:
    """Create the directory at *path* if it does not exist, and return it."""
    os.makedirs(path, exist_ok=True)
    return path


def safe_filename(filename: str) -> str:
    """Return a filesystem-safe version of *filename*.

    This is a lightweight wrapper around Werkzeug's ``secure_filename``.
    """
    from werkzeug.utils import secure_filename

    return secure_filename(filename)
