from datetime import date, timedelta
from uuid import uuid4

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import ValidationError

from app.main import app
from app.db.engine import get_engine
from app.db.models import User
from app.db.session import get_db
from app.core.tokens import create_access_token

from app.schemas.applications import (
    ApplicationCreate,
    ApplicationUpdate,
)

from app.services.applications import (
    create_application,
    get_application,
    list_applications,
    update_application,
    delete_application,
    get_statistics,
)


@pytest.fixture
def db():

    with get_engine().connect() as connection:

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
def payload():

    return ApplicationCreate(
        company="Demo Technology",
        job_title="Python Developer",
        location="Chennai",
        status="saved",
        job_url="https://example.invalid/job",
        notes="Synthetic test application.",
    )


def test_invalid_status():

    with pytest.raises(ValidationError):

        ApplicationCreate(
            company="Demo",
            job_title="Developer",
            status="invalid",
        )


def test_blank_company():

    with pytest.raises(ValidationError):

        ApplicationCreate(
            company="   ",
            job_title="Developer",
        )


def test_application_creation(db, users, payload):

    user, _ = users

    result = create_application(
        db, user.id, payload
    )

    assert result.id
    assert result.company == "Demo Technology"
    assert result.status == "saved"


def test_application_persistence(db, users, payload):

    user, _ = users

    created = create_application(
        db, user.id, payload
    )

    db.expire_all()

    result = get_application(
        db, user.id, created.id
    )

    assert result is not None
    assert result.job_title == "Python Developer"


def test_list_applications(db, users, payload):

    user, _ = users

    create_application(db, user.id, payload)
    create_application(db, user.id, payload)

    assert len(
        list_applications(db, user.id)
    ) == 2


def test_status_filter(db, users, payload):

    user, _ = users

    create_application(db, user.id, payload)

    create_application(
        db,
        user.id,
        payload.model_copy(
            update={"status": "applied"}
        ),
    )

    results = list_applications(
        db, user.id, status="applied"
    )

    assert len(results) == 1
    assert results[0].status == "applied"


def test_status_update(db, users, payload):

    user, _ = users

    created = create_application(
        db, user.id, payload
    )

    result = update_application(
        db,
        user.id,
        created.id,
        ApplicationUpdate(
            status="interview",
            notes="Interview scheduled.",
        ),
    )

    assert result.status == "interview"
    assert result.notes == "Interview scheduled."


def test_null_company_rejected(db, users, payload):

    user, _ = users

    created = create_application(
        db, user.id, payload
    )

    with pytest.raises(ValueError):

        update_application(
            db,
            user.id,
            created.id,
            ApplicationUpdate(company=None),
        )


def test_user_isolation(db, users, payload):

    first, second = users

    created = create_application(
        db, first.id, payload
    )

    assert get_application(
        db, second.id, created.id
    ) is None

    assert list_applications(
        db, second.id
    ) == []


def test_unauthorized_update(db, users, payload):

    first, second = users

    created = create_application(
        db, first.id, payload
    )

    result = update_application(
        db,
        second.id,
        created.id,
        ApplicationUpdate(status="offer"),
    )

    assert result is None
    assert created.status == "saved"


def test_unauthorized_delete(db, users, payload):

    first, second = users

    created = create_application(
        db, first.id, payload
    )

    assert not delete_application(
        db, second.id, created.id
    )

    assert get_application(
        db, first.id, created.id
    ) is not None


def test_application_deletion(db, users, payload):

    user, _ = users

    created = create_application(
        db, user.id, payload
    )

    assert delete_application(
        db, user.id, created.id
    )

    assert list_applications(
        db, user.id
    ) == []


def test_statistics(db, users, payload):

    user, _ = users

    create_application(
        db,
        user.id,
        payload.model_copy(
            update={
                "status": "applied",
                "deadline": date.today() + timedelta(days=2),
            }
        ),
    )

    create_application(
        db,
        user.id,
        payload.model_copy(
            update={
                "status": "saved",
                "deadline": date.today() - timedelta(days=2),
            }
        ),
    )

    result = get_statistics(db, user.id)

    assert result.total == 2
    assert result.by_status["applied"] == 1
    assert result.by_status["saved"] == 1
    assert result.upcoming_deadlines == 1
    assert result.overdue_deadlines == 1


def test_authentication_required():

    with TestClient(app) as client:

        response = client.get(
            "/api/v1/applications"
        )

        assert response.status_code == 401


def test_complete_application_api(db, users, payload):

    first, second = users

    headers = {
        "Authorization": (
            f"Bearer {create_access_token(first.id)}"
        )
    }

    other_headers = {
        "Authorization": (
            f"Bearer {create_access_token(second.id)}"
        )
    }

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db

    try:

        with TestClient(app) as client:

            response = client.post(
                "/api/v1/applications",
                headers=headers,
                json=payload.model_dump(mode="json"),
            )

            assert response.status_code == 201

            application_id = response.json()["id"]

            url = (
                f"/api/v1/applications/{application_id}"
            )

            response = client.get(
                url, headers=headers
            )

            assert response.status_code == 200

            response = client.patch(
                url,
                headers=headers,
                json={"status": "interview"},
            )

            assert response.status_code == 200
            assert response.json()["status"] == "interview"

            response = client.get(
                url, headers=other_headers
            )

            assert response.status_code == 404

            response = client.get(
                "/api/v1/applications/statistics",
                headers=headers,
            )

            assert response.status_code == 200
            assert response.json()["total"] == 1

            response = client.delete(
                url, headers=other_headers
            )

            assert response.status_code == 404

            response = client.delete(
                url, headers=headers
            )

            assert response.status_code == 200

            response = client.get(
                "/api/v1/applications",
                headers=headers,
            )

            assert response.status_code == 200
            assert response.json() == []

    finally:

        app.dependency_overrides.pop(
            get_db, None
        )