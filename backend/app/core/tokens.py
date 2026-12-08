"""JWT access token creation and validation."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from app.core.config import get_settings


ALGORITHM = "HS256"
ISSUER = "skillmirror"
AUDIENCE = "skillmirror-api"


def create_access_token(user_id: UUID) -> str:
    """Create a signed access token for a user."""

    settings = get_settings()
    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.jwt_access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=ALGORITHM,
    )


def decode_access_token(token: str) -> UUID:
    """Validate a token and return its associated user ID."""

    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        audience=AUDIENCE,
        options={
            "require": [
                "sub",
                "iat",
                "exp",
                "iss",
                "aud",
                "type",
            ]
        },
    )

    if payload["type"] != "access":
        raise ValueError("Invalid token type")

    return UUID(payload["sub"])
