"""
Database Package
~~~~~~~~~~~~~~~~

This package previously contained the SQLAlchemy database setup.
All data is now persisted to JSON files via
:class:`~molecular.app.services.storage_service.StorageService`.

The ``init_db`` function is kept as a no-op for backward compatibility
with the application factory.
"""


def init_db(app):
    """No-op: data is stored in JSON files, not a database.

    This function exists for backward compatibility with the application
    factory. It ensures model classes are imported so they are registered.
    """
    with app.app_context():
        from ..app.models import (  # noqa: F401
            Experiment,
            Project,
            Protein,
            User,
            Team,
        )
