"""Career Explorer catalogue and API tests."""

from uuid import uuid4

from fastapi.testclient import TestClient

from app.data.career_catalog import (
    CAREERS,
    SKILLS,
    validate_catalog,
)
from app.main import app
from app.services.career import escape_search


client = TestClient(app)


def test_catalog_validation():
    validate_catalog()


def test_catalog_career_count():
    assert len(CAREERS) == 20


def test_catalog_skill_count():
    assert len(SKILLS) >= 100


def test_catalog_unique_slugs():
    slugs = [item["slug"] for item in CAREERS]

    assert len(slugs) == len(set(slugs))


def test_catalog_skill_weights():
    for career in CAREERS:
        for weight in career["skills"].values():
            assert 1 <= weight <= 5


def test_catalog_skill_references():
    for career in CAREERS:
        assert set(career["skills"]).issubset(SKILLS)


def test_catalog_category_count():
    categories = {
        item["category"] for item in CAREERS
    }

    assert len(categories) == 7


def test_search_wildcard_escaping():
    assert escape_search("100%") == r"100\%"
    assert escape_search("a_b") == r"a\_b"


def test_invalid_page_rejected():
    response = client.get(
        "/api/v1/careers?page=0"
    )

    assert response.status_code == 422


def test_invalid_page_size_rejected():
    response = client.get(
        "/api/v1/careers?page_size=101"
    )

    assert response.status_code == 422


def test_bookmarks_require_authentication():
    response = client.get(
        "/api/v1/careers/bookmarks"
    )

    assert response.status_code == 401


def test_add_bookmark_requires_authentication():
    response = client.put(
        f"/api/v1/careers/bookmarks/{uuid4()}"
    )

    assert response.status_code == 401


def test_remove_bookmark_requires_authentication():
    response = client.delete(
        f"/api/v1/careers/bookmarks/{uuid4()}"
    )

    assert response.status_code == 401
