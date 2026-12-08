"""Authentication and user profile endpoints."""

from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import (
    CurrentUser,
    DatabaseSession,
)
from app.core.tokens import create_access_token
from app.db.models import UserProfile
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    ProfileResponse,
    ProfileUpdate,
)
from app.services.auth import (
    register_user,
    authenticate_user,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: UserRegister,
    db: DatabaseSession,
):
    """Register a new SkillMirror account."""

    try:
        return register_user(db, data)

    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        ) from None


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    data: UserLogin,
    db: DatabaseSession,
):
    """Authenticate a user and issue an access token."""

    try:
        user = authenticate_user(db, data)

    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    return TokenResponse(
        access_token=create_access_token(user.id)
    )


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: CurrentUser,
):
    """Return the authenticated user's account."""

    return current_user


@router.get(
    "/profile",
    response_model=ProfileResponse,
)
def get_profile(
    current_user: CurrentUser,
):
    """Return the authenticated user's career profile."""

    if current_user.profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found",
        )

    return current_user.profile


@router.put(
    "/profile",
    response_model=ProfileResponse,
)
def update_profile(
    data: ProfileUpdate,
    current_user: CurrentUser,
    db: DatabaseSession,
):
    """Replace the authenticated user's editable profile."""

    profile = current_user.profile

    if profile is None:
        profile = UserProfile(
            user_id=current_user.id,
            full_name=data.full_name,
        )

        current_user.profile = profile

    for field, value in data.model_dump().items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile
