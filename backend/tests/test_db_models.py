"""Essential ORM model validation tests."""

from sqlalchemy import CheckConstraint
from sqlalchemy.orm import configure_mappers

from app.db.base import Base
from app.db.models import (
    User,
    UserProfile,
    Career,
    Skill,
    CareerSkill,
    UserSkill,
    Resume,
    CareerBookmark,
)


import app.db.generated_question

import app.db.models
import app.db.opportunity_bookmark
import app.db.job_application

EXPECTED_TABLES = {
    "skillmirror.users",
    "skillmirror.user_profiles",
    "skillmirror.careers",
    "skillmirror.skills",
    "skillmirror.career_skills",
    "skillmirror.user_skills",
    "skillmirror.resumes",
    "skillmirror.career_bookmarks",
    "skillmirror.opportunity_bookmarks",
    "skillmirror.job_applications",
    "skillmirror.generated_questions",
}


def test_all_models_registered():
    assert set(Base.metadata.tables) == EXPECTED_TABLES


def test_orm_relationships_configured():
    configure_mappers()

    assert User.profile.property.mapper.class_ is UserProfile
    assert User.resumes.property.mapper.class_ is Resume
    assert Career.skill_requirements.property.mapper.class_ is CareerSkill


def test_all_tables_use_application_schema():
    for table in Base.metadata.tables.values():
        assert table.schema == "skillmirror"


def test_all_tables_have_primary_keys():
    for table in Base.metadata.tables.values():
        assert len(table.primary_key.columns) >= 1


def test_unique_user_email():
    assert User.__table__.c.email.unique is True


def test_association_primary_keys():
    for model in (CareerSkill, UserSkill, CareerBookmark):
        assert len(model.__table__.primary_key.columns) == 2


def test_skill_constraints():
    for model in (CareerSkill, UserSkill):
        constraints = [
            constraint
            for constraint in model.__table__.constraints
            if isinstance(constraint, CheckConstraint)
        ]

        assert len(constraints) >= 1


def test_timestamp_columns():
    for model in (User, UserProfile, Career, Skill, Resume):
        assert "created_at" in model.__table__.columns
        assert "updated_at" in model.__table__.columns
