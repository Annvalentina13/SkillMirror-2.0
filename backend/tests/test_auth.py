"""Authentication security and validation tests."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
import pytest

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import get_settings
from app.core.tokens import (
    create_access_token,
    decode_access_token,
    ALGORITHM,
    ISSUER,
    AUDIENCE,
)
from app.schemas.auth import UserRegister, ProfileUpdate
from app.main import app


client = TestClient(app)


def test_token_round_trip():
    user_id = uuid4()

    token = create_access_token(user_id)

    assert decode_access_token(token) == user_id


def test_invalid_token_rejected():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid-token")


def test_expired_token_rejected():
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
            "iss": ISSUER,
            "aud": AUDIENCE,
            "type": "access",
        },
        get_settings().jwt_secret_key.get_secret_value(),
        algorithm=ALGORITHM,
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_wrong_signature_rejected():
    user_id = uuid4()

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": str(user_id),
            "iat": now,
            "exp": now + timedelta(minutes=30),
            "iss": ISSUER,
            "aud": AUDIENCE,
            "type": "access",
        },
        "incorrect-test-key-not-used-by-skillmirror",
        algorithm=ALGORITHM,
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_invalid_email_rejected():
    with pytest.raises(ValidationError):
        UserRegister(
            email="invalid-email",
            password="ExamplePassword123!",
            full_name="Demo User",
        )


def test_short_password_rejected():
    with pytest.raises(ValidationError):
        UserRegister(
            email="demo@example.com",
            password="short",
            full_name="Demo User",
        )


def test_negative_experience_rejected():
    with pytest.raises(ValidationError):
        ProfileUpdate(
            full_name="Demo User",
            experience_years=-1,
        )


def test_protected_endpoint_requires_token():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_protected_endpoint_rejects_invalid_token():
    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        },
    )

    assert response.status_code == 401
