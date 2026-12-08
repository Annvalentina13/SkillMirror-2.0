"""Authentication and user profile API schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)
from typing import Annotated


FullName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=120,
    ),
]


class UserRegister(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=12,
        max_length=128,
    )

    full_name: FullName


class UserLogin(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128,
    )


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProfileUpdate(BaseModel):
    full_name: FullName
    education: str | None = Field(
        default=None,
        max_length=255,
    )
    experience_years: int = Field(
        default=0,
        ge=0,
        le=80,
    )
    interests: str | None = Field(
        default=None,
        max_length=2000,
    )
    country: str | None = Field(
        default=None,
        max_length=100,
    )


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID
    full_name: str
    education: str | None
    experience_years: int
    interests: str | None
    country: str | None
