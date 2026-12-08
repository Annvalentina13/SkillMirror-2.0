"""Authentication business logic."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
)
from app.db.models import User, UserProfile
from app.schemas.auth import UserRegister, UserLogin


DUMMY_PASSWORD_HASH = hash_password(
    "unused-dummy-password-for-validation"
)


class EmailAlreadyRegisteredError(Exception):
    """Email already belongs to an existing user."""


class InvalidCredentialsError(Exception):
    """Invalid login credentials."""


def register_user(
    db: Session,
    data: UserRegister,
) -> User:
    """Create a user and their profile atomically."""

    email = str(data.email).strip().lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user is not None:
        raise EmailAlreadyRegisteredError()

    user = User(
        email=email,
        password_hash=hash_password(data.password),
        is_active=True,
    )

    user.profile = UserProfile(
        full_name=data.full_name,
    )

    db.add(user)

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        constraint = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None,
        )

        if constraint == "uq_users_email":
            raise EmailAlreadyRegisteredError() from exc

        raise

    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    data: UserLogin,
) -> User:
    """Verify credentials and return an active user."""

    email = str(data.email).strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    stored_hash = (
        user.password_hash
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    valid_password = verify_password(
        data.password,
        stored_hash,
    )

    if (
        user is None
        or not valid_password
        or not user.is_active
    ):
        raise InvalidCredentialsError()

    return user
