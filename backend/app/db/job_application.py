from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import (
    Date,
    ForeignKey,
    String,
    Text,
    Uuid,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class JobApplication(TimestampMixin, Base):

    __tablename__ = "job_applications"

    __table_args__ = (
        CheckConstraint(
            "status IN ('saved', 'applied', "
            "'assessment', 'interview', "
            "'offer', 'rejected', 'withdrawn')",
            name="valid_application_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    user_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "skillmirror.users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    company: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    job_title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    location: Mapped[str | None] = mapped_column(
        String(200)
    )

    job_url: Mapped[str | None] = mapped_column(
        String(2048)
    )

    opportunity_id: Mapped[str | None] = mapped_column(
        String(255)
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="saved",
        nullable=False,
    )

    applied_on: Mapped[date | None] = mapped_column(
        Date
    )

    deadline: Mapped[date | None] = mapped_column(
        Date
    )

    notes: Mapped[str | None] = mapped_column(
        Text
    )