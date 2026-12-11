from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
)


ApplicationStatus = Literal[
    "saved",
    "applied",
    "assessment",
    "interview",
    "offer",
    "rejected",
    "withdrawn",
]


class ApplicationCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    company: str = Field(
        min_length=1,
        max_length=200,
    )

    job_title: str = Field(
        min_length=1,
        max_length=200,
    )

    location: str | None = Field(
        default=None,
        max_length=200,
    )

    job_url: HttpUrl | None = None

    opportunity_id: str | None = Field(
        default=None,
        max_length=255,
    )

    status: ApplicationStatus = "saved"

    applied_on: date | None = None
    deadline: date | None = None

    notes: str | None = Field(
        default=None,
        max_length=10000,
    )


class ApplicationUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    company: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    job_title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )

    location: str | None = Field(
        default=None,
        max_length=200,
    )

    job_url: HttpUrl | None = None
    status: ApplicationStatus | None = None

    applied_on: date | None = None
    deadline: date | None = None

    notes: str | None = Field(
        default=None,
        max_length=10000,
    )


class ApplicationResponse(ApplicationCreate):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID
    created_at: datetime
    updated_at: datetime


class ApplicationStatistics(BaseModel):

    total: int
    by_status: dict[str, int]
    upcoming_deadlines: int
    overdue_deadlines: int