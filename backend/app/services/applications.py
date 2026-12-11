from datetime import date, timedelta
from typing import get_args
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.job_application import JobApplication

from app.schemas.applications import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatistics,
    ApplicationStatus,
)


def get_application(
    db: Session,
    user_id: UUID,
    application_id: UUID,
):

    return db.scalar(
        select(JobApplication).where(
            JobApplication.id == application_id,
            JobApplication.user_id == user_id,
        )
    )


def create_application(
    db: Session,
    user_id: UUID,
    payload: ApplicationCreate,
):

    data = payload.model_dump()

    if data["job_url"] is not None:
        data["job_url"] = str(data["job_url"])

    application = JobApplication(
        user_id=user_id,
        **data,
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    return application


def list_applications(
    db: Session,
    user_id: UUID,
    status: str | None = None,
    offset: int = 0,
    limit: int = 100,
):

    statement = select(JobApplication).where(
        JobApplication.user_id == user_id
    )

    if status is not None:

        statement = statement.where(
            JobApplication.status == status
        )

    statement = (
        statement
        .order_by(JobApplication.created_at.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(
        db.scalars(statement).all()
    )


def update_application(
    db: Session,
    user_id: UUID,
    application_id: UUID,
    payload: ApplicationUpdate,
):

    application = get_application(
        db,
        user_id,
        application_id,
    )

    if application is None:
        return None

    changes = payload.model_dump(
        exclude_unset=True
    )

    for key in ("company", "job_title", "status"):

        if key in changes and changes[key] is None:
            raise ValueError(
                f"{key} cannot be null."
            )

    if changes.get("job_url") is not None:
        changes["job_url"] = str(changes["job_url"])

    for key, value in changes.items():
        setattr(application, key, value)

    db.commit()
    db.refresh(application)

    return application


def delete_application(
    db: Session,
    user_id: UUID,
    application_id: UUID,
):

    application = get_application(
        db,
        user_id,
        application_id,
    )

    if application is None:
        return False

    db.delete(application)
    db.commit()

    return True


def get_statistics(
    db: Session,
    user_id: UUID,
) -> ApplicationStatistics:

    applications = db.scalars(
        select(JobApplication).where(
            JobApplication.user_id == user_id
        )
    ).all()

    counts = {
        status: 0
        for status in get_args(ApplicationStatus)
    }

    upcoming = 0
    overdue = 0

    today = date.today()
    next_week = today + timedelta(days=7)

    terminal = {
        "offer", "rejected", "withdrawn"
    }

    for application in applications:

        counts[application.status] += 1

        if (
            application.deadline is None
            or application.status in terminal
        ):
            continue

        if application.deadline < today:
            overdue += 1

        elif application.deadline <= next_week:
            upcoming += 1

    return ApplicationStatistics(
        total=len(applications),
        by_status=counts,
        upcoming_deadlines=upcoming,
        overdue_deadlines=overdue,
    )