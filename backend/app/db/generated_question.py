"""Persistent AI-generated assessment and interview questions."""

from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    Text,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, DB_SCHEMA


class GeneratedQuestion(TimestampMixin, Base):
    """Store generated questions and private evaluation data."""

    __tablename__ = "generated_questions"

    __table_args__ = (
        CheckConstraint(
            "question_type IN ('assessment', 'interview')",
            name="valid_question_type",
        ),
        CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="valid_difficulty",
        ),
        CheckConstraint(
            "length(trim(skill)) > 0",
            name="nonempty_skill",
        ),
        CheckConstraint(
            "length(trim(prompt)) > 0",
            name="nonempty_prompt",
        ),
        Index(
            "ix_generated_questions_owner_type",
            "user_id",
            "question_type",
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
            f"{DB_SCHEMA}.users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    question_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    skill: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    payload: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="groq",
    )

    model: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
