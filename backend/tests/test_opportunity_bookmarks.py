from uuid import uuid4

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.main import app
from app.db.engine import get_engine
from app.db.models import User
from app.db.session import get_db

from app.core.tokens import create_access_token

from app.schemas.opportunity import Opportunity

from app.services.opportunity_bookmarks import (
    add_bookmark,
    list_bookmarks,
    remove_bookmark,
)


@pytest.fixture
def db():

    engine = get_engine()

    with engine.connect() as connection:

        database = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        connection.rollback()

        assert database in (
            "skillmirror_dev",
            "skillmirror_test",
        )

        transaction = connection.begin()

        session = Session(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        try:
            yield session
        finally:
            session.close()

            if transaction.is_active:
                transaction.rollback()


@pytest.fixture
def users(db):

    first = User(
        id=uuid4(),
        email=f"{uuid4()}@example.invalid",
        password_hash="not-a-login-password",
        is_active=True,
    )

    second = User(
        id=uuid4(),
        email=f"{uuid4()}@example.invalid",
        password_hash="not-a-login-password",
        is_active=True,
    )

    db.add_all([first, second])
    db.commit()

    return first, second


@pytest.fixture
def opportunity():

    return Opportunity(
        id=f"mock:in:{uuid4()}",
        provider="mock",
        title="Python Developer",
        company="Demo Company",
        location="Chennai",
        country="in",
        description="Synthetic test opportunity.",
        required_skills=["Python", "Git"],
        apply_url="https://example.invalid/test",
    )


def test_bookmark_creation(
    db, users, opportunity
):

    user, _ = users

    result = add_bookmark(
        db, user.id, opportunity
    )

    assert result["id"]
    assert result["provider"] == "mock"
    assert result["opportunity_id"] == opportunity.id


def test_bookmark_persistence(
    db, users, opportunity
):

    user, _ = users

    saved = add_bookmark(
        db, user.id, opportunity
    )

    db.expire_all()

    bookmarks = list_bookmarks(
        db, user.id
    )

    assert len(bookmarks) == 1
    assert bookmarks[0]["id"] == saved["id"]
    assert (
        bookmarks[0]["opportunity"]["title"]
        == "Python Developer"
    )


def test_duplicate_prevention(
    db, users, opportunity
):

    user, _ = users

    first = add_bookmark(
        db, user.id, opportunity
    )

    second = add_bookmark(
        db, user.id, opportunity
    )

    assert first["id"] == second["id"]

    assert len(
        list_bookmarks(db, user.id)
    ) == 1


def test_bookmark_user_isolation(
    db, users, opportunity
):

    first, second = users

    add_bookmark(
        db, first.id, opportunity
    )

    assert len(
        list_bookmarks(db, first.id)
    ) == 1

    assert list_bookmarks(
        db, second.id
    ) == []


def test_independent_user_bookmarks(
    db, users, opportunity
):

    first, second = users

    a = add_bookmark(
        db, first.id, opportunity
    )

    b = add_bookmark(
        db, second.id, opportunity
    )

    assert a["id"] != b["id"]


def test_bookmark_deletion(
    db, users, opportunity
):

    from uuid import UUID

    user, _ = users

    saved = add_bookmark(
        db, user.id, opportunity
    )

    result = remove_bookmark(
        db,
        user.id,
        UUID(saved["id"]),
    )

    assert result["deleted"] is True
    assert list_bookmarks(db, user.id) == []


def test_unauthorized_deletion(
    db, users, opportunity
):

    from uuid import UUID

    first, second = users

    saved = add_bookmark(
        db, first.id, opportunity
    )

    result = remove_bookmark(
        db,
        second.id,
        UUID(saved["id"]),
    )

    assert result["deleted"] is False

    assert len(
        list_bookmarks(db, first.id)
    ) == 1


def test_missing_bookmark_deletion(
    db, users
):

    user, _ = users

    result = remove_bookmark(
        db, user.id, uuid4()
    )

    assert result["deleted"] is False


def test_real_jwt_bookmark_workflow(
    db, users, opportunity
):

    user, other_user = users

    token = create_access_token(user.id)
    other_token = create_access_token(
        other_user.id
    )

    headers = {
        "Authorization": f"Bearer {token}"
    }

    other_headers = {
        "Authorization": f"Bearer {other_token}"
    }

    def override_db():
        yield db

    app.dependency_overrides[get_db] = (
        override_db
    )

    try:
        with TestClient(app) as client:

            response = client.post(
                "/api/v1/opportunities/bookmarks",
                headers=headers,
                json=opportunity.model_dump(
                    mode="json"
                ),
            )

            assert response.status_code == 200

            bookmark_id = response.json()["id"]

            response = client.get(
                "/api/v1/opportunities/bookmarks",
                headers=headers,
            )

            assert response.status_code == 200
            assert len(response.json()) == 1

            response = client.delete(
                f"/api/v1/opportunities/bookmarks/{bookmark_id}",
                headers=other_headers,
            )

            assert response.status_code == 404

            response = client.delete(
                f"/api/v1/opportunities/bookmarks/{bookmark_id}",
                headers=headers,
            )

            assert response.status_code == 200

            response = client.get(
                "/api/v1/opportunities/bookmarks",
                headers=headers,
            )

            assert response.json() == []

    finally:
        app.dependency_overrides.pop(
            get_db, None
        )