from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_current_user
from app.services.opportunity import (
    get_opportunity_service,
    OpportunityService,
)
from app.services.providers.mock import MockProvider

from unittest.mock import patch


@pytest.fixture
def client():

    user = SimpleNamespace(
        id=uuid4(),
        is_active=True,
    )

    app.dependency_overrides[get_current_user] = (
        lambda: user
    )

    service = OpportunityService(MockProvider())

    try:
        with patch(
            "app.api.opportunities.get_opportunity_service",
            return_value=service,
        ):
            with TestClient(app) as test_client:
                yield test_client
    finally:
        app.dependency_overrides.pop(
            get_current_user, None
        )


def test_provider_requires_authentication():

    with TestClient(app) as client:

        response = client.get(
            "/api/v1/opportunities/providers"
        )

        assert response.status_code == 401


def test_search_requires_authentication():

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/opportunities/search",
            json={"query": "Python"},
        )

        assert response.status_code == 401


def test_market_requires_authentication():

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/market/analyze",
            json={"query": "Python"},
        )

        assert response.status_code == 401


def test_provider_status(client):

    response = client.get(
        "/api/v1/opportunities/providers"
    )

    assert response.status_code == 200
    assert response.json()["active_provider"] == "mock"


def test_opportunity_search(client):

    response = client.post(
        "/api/v1/opportunities/search",
        json={
            "query": "Python",
            "skills": ["Python", "Git", "SQL"],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "mock"
    assert data["total_results"] == 7


def test_internship_search(client):

    response = client.post(
        "/api/v1/opportunities/search",
        json={
            "query": "Python",
            "employment_type": "internship",
        },
    )

    assert response.status_code == 200
    assert response.json()["total_results"] == 3


def test_invalid_search(client):

    response = client.post(
        "/api/v1/opportunities/search",
        json={
            "query": "Python",
            "page": 0,
        },
    )

    assert response.status_code == 422


def test_market_analysis(client):

    response = client.post(
        "/api/v1/market/analyze",
        json={"query": "Python"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["is_demo"] is True
    assert data["analyzed_opportunities"] == 7
    assert data["top_skills"]
    assert data["salary_summaries"]


def test_bookmarks_require_authentication():

    with TestClient(app) as client:

        response = client.get(
            "/api/v1/opportunities/bookmarks"
        )

        assert response.status_code == 401