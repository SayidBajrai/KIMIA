"""
Core Application Tests
~~~~~~~~~~~~~~~~~~~~~~

Smoke tests that verify the Flask application factory, configuration,
and basic route rendering - all using JSON file storage.
"""

import pytest
from kimia import create_app
from kimia.config import TestingConfig
from kimia.app.services.settings_service import SettingsService
from kimia.app.services.storage_service import StorageService


@pytest.fixture()
def app():
    """Create a fresh application instance for each test."""
    application = create_app(TestingConfig)
    with application.app_context():
        import os
        os.makedirs(application.instance_path, exist_ok=True)
    yield application


@pytest.fixture()
def client(app):
    """A test client for the application."""
    return app.test_client()


@pytest.fixture(autouse=True)
def clean_storage(app):
    """Clean all JSON storage before and after each test."""
    with app.app_context():
        import shutil
        data_dir = StorageService._get_data_dir()
        if data_dir.exists():
            shutil.rmtree(str(data_dir))
    yield
    with app.app_context():
        import shutil
        data_dir = StorageService._get_data_dir()
        if data_dir.exists():
            shutil.rmtree(str(data_dir))


# ---- Application factory ---------------------------------------------------


class TestAppFactory:
    def test_create_app(self):
        """The factory should return a Flask instance."""
        app = create_app(TestingConfig)
        assert app is not None
        assert app.name == "kimia"

    def test_testing_config(self):
        """The TestingConfig should enable testing mode."""
        app = create_app(TestingConfig)
        assert app.testing is True
        assert app.debug is True

    def test_config_values(self):
        """Key configuration values should be set."""
        app = create_app(TestingConfig)
        assert app.config["SECRET_KEY"] is not None


# ---- Settings Service tests ------------------------------------------------


class TestSettingsService:
    def test_get_port_default(self, app):
        with app.app_context():
            assert SettingsService.get_port(app) == 5000


# ---- Storage Service tests -------------------------------------------------


class TestStorageService:
    def test_create_and_get(self, app):
        with app.app_context():
            data = {"name": "Test", "value": 42}
            created = StorageService.create("widgets", data)
            assert created["id"] is not None
            assert created["name"] == "Test"

            fetched = StorageService.get("widgets", created["id"])
            assert fetched is not None
            assert fetched["value"] == 42

    def test_list(self, app):
        with app.app_context():
            StorageService.create("widgets", {"name": "A"})
            StorageService.create("widgets", {"name": "B"})
            all_items = StorageService.list("widgets")
            assert len(all_items) == 2

    def test_update(self, app):
        with app.app_context():
            created = StorageService.create("widgets", {"name": "Old"})
            updated = StorageService.update("widgets", created["id"], {"name": "New"})
            assert updated is not None
            assert updated["name"] == "New"

    def test_delete(self, app):
        with app.app_context():
            created = StorageService.create("widgets", {"name": "DeleteMe"})
            assert StorageService.delete("widgets", created["id"]) is True
            assert StorageService.get("widgets", created["id"]) is None

    def test_query(self, app):
        with app.app_context():
            StorageService.create("widgets", {"color": "red", "size": "S"})
            StorageService.create("widgets", {"color": "blue", "size": "M"})
            StorageService.create("widgets", {"color": "red", "size": "L"})
            red_items = StorageService.query("widgets", color="red")
            assert len(red_items) == 2

    def test_count(self, app):
        with app.app_context():
            StorageService.create("widgets", {"color": "red"})
            StorageService.create("widgets", {"color": "blue"})
            assert StorageService.count("widgets") == 2
            assert StorageService.count("widgets", color="red") == 1


# ---- Route tests -----------------------------------------------------------


class TestRoutes:
    def test_dashboard(self, client):
        """The dashboard should return 200."""
        resp = client.get("/")
        assert resp.status_code == 200
        assert b"KIMIA" in resp.data

    def test_about(self, client):
        """The about page should return 200."""
        resp = client.get("/about")
        assert resp.status_code == 200

    def test_settings(self, client):
        """The settings page should return 200."""
        resp = client.get("/settings")
        assert resp.status_code == 200

    def test_projects_list(self, client):
        """The projects list should return 200."""
        resp = client.get("/projects/")
        assert resp.status_code == 200

    def test_projects_create_get(self, client):
        """The project creation page should return 200."""
        resp = client.get("/projects/new")
        assert resp.status_code == 200

    def test_project_create_post(self, client):
        """Creating a project via POST should redirect."""
        resp = client.post(
            "/projects/new",
            data={"name": "Test Project", "description": "A test."},
            follow_redirects=True,
        )
        assert resp.status_code == 200
        assert b"Test Project" in resp.data

    def test_projects_view_not_found(self, client):
        """Viewing a non-existent project should redirect."""
        resp = client.get("/projects/nonexistent-id")
        assert resp.status_code == 302

    def test_404(self, client):
        """A non-existent route should return 404."""
        resp = client.get("/this-does-not-exist")
        assert resp.status_code == 404

    def test_api_health(self, client):
        """The API health endpoint should return JSON."""
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.is_json
        assert resp.get_json()["status"] == "ok"
