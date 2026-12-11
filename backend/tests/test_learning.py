from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import patch

import pytest

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app

from app.api.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.learning import RoadmapRequest

from app.services.learning import (
    generate_roadmap,
    get_curriculum,
    list_curriculum,
)

from app.data.learning_catalog import LEARNING_CATALOG


def build_roadmap(required, existing=None, hours=10):

    return generate_roadmap(
        RoadmapRequest(
            career="Software Engineer",
            existing_skills=existing or [],
            required_skills=required,
            weekly_hours=hours,
        )
    )


def test_catalogue_available():
    assert len(list_curriculum()) >= 30


def test_known_curriculum():

    result = get_curriculum("Python")

    assert result.is_curated
    assert result.topics
    assert result.estimated_hours > 0


def test_alias_resolution():

    result = get_curriculum("postgres")

    assert result.skill == "PostgreSQL"


def test_unknown_curriculum():

    result = get_curriculum("Unknown Technology")

    assert result.is_curated is False


def test_prerequisite_order():

    result = build_roadmap(["FastAPI"])

    skills = [
        item.skill for item in result.roadmap
    ]

    assert skills.index("Python") < skills.index("FastAPI")
    assert skills.index("REST API") < skills.index("FastAPI")


def test_nested_prerequisites():

    result = build_roadmap(["PyTorch"])

    skills = [
        item.skill for item in result.roadmap
    ]

    assert "Python" in skills
    assert "Machine Learning" in skills
    assert "Deep Learning" in skills
    assert skills[-1] == "PyTorch"


def test_existing_skills_skipped():

    result = build_roadmap(
        ["FastAPI"],
        ["Python", "REST API"],
    )

    assert len(result.roadmap) == 1
    assert result.roadmap[0].skill == "FastAPI"


def test_duplicate_skills():

    result = build_roadmap(
        ["Python", "python", "Python"]
    )

    assert len(result.roadmap) == 1


def test_complete_readiness():

    result = build_roadmap(
        ["Python"],
        ["Python"],
    )

    assert result.readiness_percent == 100
    assert result.roadmap == []
    assert result.estimated_total_weeks == 0


def test_weekly_schedule():

    result = build_roadmap(
        ["Python"],
        hours=5,
    )

    assert result.estimated_total_hours == 25
    assert result.estimated_total_weeks == 5


def test_faster_schedule():

    slow = build_roadmap(["Python"], hours=5)
    fast = build_roadmap(["Python"], hours=10)

    assert (
        fast.estimated_total_weeks
        < slow.estimated_total_weeks
    )


def test_invalid_weekly_hours():

    with pytest.raises(ValidationError):

        RoadmapRequest(
            career="Developer",
            required_skills=["Python"],
            weekly_hours=0,
        )


def test_blank_required_skills():

    with pytest.raises(ValueError):
        build_roadmap(["   "])


def test_generic_curriculum_warning():

    result = build_roadmap(["Unknown Technology"])

    assert any(
        "generic" in warning
        for warning in result.warnings
    )


def test_circular_dependencies(monkeypatch):

    monkeypatch.setitem(
        LEARNING_CATALOG["Python"],
        "prerequisites",
        ["Python"],
    )

    with pytest.raises(
        ValueError,
        match="Circular prerequisite",
    ):
        build_roadmap(["Python"])


@pytest.fixture
def client():

    user = SimpleNamespace(
        id=uuid4(),
        is_active=True,
    )

    app.dependency_overrides[get_current_user] = (
        lambda: user
    )

    app.dependency_overrides[get_db] = (
        lambda: None
    )

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(
            get_current_user, None
        )

        app.dependency_overrides.pop(
            get_db, None
        )


def test_authentication_required():

    with TestClient(app) as client:

        response = client.get(
            "/api/v1/learning/curriculum"
        )

        assert response.status_code == 401


def test_curriculum_api(client):

    response = client.get(
        "/api/v1/learning/curriculum"
    )

    assert response.status_code == 200
    assert len(response.json()) >= 30


def test_curriculum_detail_api(client):

    response = client.get(
        "/api/v1/learning/curriculum/Python"
    )

    assert response.status_code == 200
    assert response.json()["skill"] == "Python"


def test_roadmap_api(client):

    response = client.post(
        "/api/v1/learning/roadmap",
        json={
            "career": "Backend Developer",
            "existing_skills": ["Python"],
            "required_skills": ["FastAPI", "SQL"],
            "weekly_hours": 10,
        },
    )

    assert response.status_code == 200
    assert response.json()["roadmap"]


def test_invalid_roadmap_api(client):

    response = client.post(
        "/api/v1/learning/roadmap",
        json={
            "career": "Developer",
            "required_skills": ["Python"],
            "weekly_hours": 0,
        },
    )

    assert response.status_code == 422


def test_career_roadmap_api(client):

    career = {
        "id": str(uuid4()),
        "slug": "backend-developer",
        "title": "Backend Developer",
        "category": "Technology",
        "description": "Backend application development",
        "skill_requirements": [
            {
                "skill": {
                    "id": str(uuid4()),
                    "name": "FastAPI",
                    "category": "Backend",
                },
                "weight": 5,
                "is_required": True,
            }
        ],
    }

    with patch(
        "app.api.learning.get_career_detail",
        return_value=career,
    ):

        response = client.post(
            "/api/v1/learning/roadmap/career/backend-developer",
            json={
                "existing_skills": ["Python"],
                "weekly_hours": 10,
            },
        )

    assert response.status_code == 200
    assert response.json()["career"] == "Backend Developer"


def test_missing_career_api(client):

    with patch(
        "app.api.learning.get_career_detail",
        return_value=None,
    ):

        response = client.post(
            "/api/v1/learning/roadmap/career/missing",
            json={"weekly_hours": 10},
        )

    assert response.status_code == 404