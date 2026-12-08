
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import Settings, get_settings
from app.modules.system.service import (
    get_health_status
)


client = TestClient(app)


def test_health_service():

    result = get_health_status()

    assert result.status == "healthy"


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == (
        get_settings().app_name
    )
    assert response.json()["status"] == "running"


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }


def test_versioned_health_endpoint():

    response = client.get(
        "/api/v1/system/health"
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }


def test_system_info_endpoint():

    response = client.get(
        "/api/v1/system/info"
    )

    assert response.status_code == 200

    data = response.json()
    settings = get_settings()

    assert data["application"] == settings.app_name
    assert data["version"] == settings.app_version
    assert data["environment"] == settings.app_env


def test_invalid_endpoint():

    response = client.get(
        "/api/v1/nonexistent"
    )

    assert response.status_code == 404


def test_configuration():

    settings = Settings(
    _env_file=None,
    app_env="testing",
    app_debug=False,
    jwt_secret_key="test-only-secret-key-not-for-production-123456"
    )

    assert settings.app_env == "testing"
    assert settings.app_debug is False
