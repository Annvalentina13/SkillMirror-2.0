"""Core SkillMirror MVP database models."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, DB_SCHEMA


# ==================================================
# 1. USER ACCOUNT
# ==================================================

class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    email: Mapped[str] = mapped_column(
        String(254),
        unique=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    profile: Mapped[UserProfile | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    resumes: Mapped[list[Resume]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


# ==================================================
# 2. USER PROFILE
# ==================================================

class UserProfile(TimestampMixin, Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.users.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    education: Mapped[str | None] = mapped_column(
        String(255)
    )

    experience_years: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    interests: Mapped[str | None] = mapped_column(Text)

    country: Mapped[str | None] = mapped_column(
        String(100)
    )

    user: Mapped[User] = relationship(
        back_populates="profile"
    )

    __table_args__ = (
        CheckConstraint(
            "experience_years >= 0",
            name="experience_nonnegative",
        ),
    )


# ==================================================
# 3. CAREER
# ==================================================

class Career(TimestampMixin, Base):
    __tablename__ = "careers"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    slug: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    skill_requirements: Mapped[list[CareerSkill]] = relationship(
        back_populates="career",
        cascade="all, delete-orphan",
    )


# ==================================================
# 4. SKILL
# ==================================================

class Skill(TimestampMixin, Base):
    __tablename__ = "skills"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    category: Mapped[str | None] = mapped_column(
        String(100)
    )

    description: Mapped[str | None] = mapped_column(Text)


# ==================================================
# 5. CAREER-SKILL ASSOCIATION
# ==================================================

class CareerSkill(Base):
    __tablename__ = "career_skills"

    career_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.careers.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    skill_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.skills.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
        index=True,
    )

    weight: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    is_required: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    career: Mapped[Career] = relationship(
        back_populates="skill_requirements"
    )

    skill: Mapped[Skill] = relationship()

    __table_args__ = (
        CheckConstraint(
            "weight BETWEEN 1 AND 5",
            name="weight_range",
        ),
    )


# ==================================================
# 6. USER-SKILL ASSOCIATION
# ==================================================

class UserSkill(Base):
    __tablename__ = "user_skills"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.users.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    skill_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.skills.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
        index=True,
    )

    proficiency: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(30),
        default="manual",
        nullable=False,
    )

    user: Mapped[User] = relationship()
    skill: Mapped[Skill] = relationship()

    __table_args__ = (
        CheckConstraint(
            "proficiency BETWEEN 1 AND 5",
            name="proficiency_range",
        ),
    )


# ==================================================
# 7. RESUME
# ==================================================

class Resume(TimestampMixin, Base):
    __tablename__ = "resumes"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    extracted_text: Mapped[str | None] = mapped_column(
        Text
    )

    user: Mapped[User] = relationship(
        back_populates="resumes"
    )


# ==================================================
# 8. CAREER BOOKMARK
# ==================================================

class CareerBookmark(Base):
    __tablename__ = "career_bookmarks"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.users.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    career_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{DB_SCHEMA}.careers.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    user: Mapped[User] = relationship()
    career: Mapped[Career] = relationship()
