"""Career Explorer business logic."""

from math import ceil
from uuid import UUID

from sqlalchemy import delete, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from app.db.models import (
    Career,
    Skill,
    CareerSkill,
    CareerBookmark,
)


def escape_search(value: str) -> str:
    """Treat SQL LIKE wildcard characters as literal text."""

    return (
        value.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )


def search_careers(
    db: Session,
    query: str | None = None,
    category: str | None = None,
    skill: str | None = None,
    page: int = 1,
    page_size: int = 10,
):
    """Search and paginate the career catalogue."""

    conditions = []

    if query and query.strip():

        pattern = f"%{escape_search(query.strip())}%"

        conditions.append(
            or_(
                Career.title.ilike(pattern, escape="\\"),
                Career.description.ilike(pattern, escape="\\"),
                Career.category.ilike(pattern, escape="\\"),
                Career.skill_requirements.any(
                    CareerSkill.skill.has(
                        Skill.name.ilike(pattern, escape="\\")
                    )
                ),
            )
        )

    if category and category.strip():
        conditions.append(
            func.lower(Career.category)
            == category.strip().lower()
        )

    if skill and skill.strip():
        conditions.append(
            Career.skill_requirements.any(
                CareerSkill.skill.has(
                    func.lower(Skill.name)
                    == skill.strip().lower()
                )
            )
        )

    total = db.scalar(
        select(func.count())
        .select_from(Career)
        .where(*conditions)
    )

    statement = (
        select(Career)
        .where(*conditions)
        .order_by(Career.title, Career.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    items = list(db.scalars(statement))

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size),
    }


def get_career_detail(
    db: Session,
    slug: str,
):
    """Retrieve one career and its associated skills."""

    statement = (
        select(Career)
        .where(Career.slug == slug)
        .options(
            selectinload(Career.skill_requirements)
            .selectinload(CareerSkill.skill)
        )
    )

    career = db.scalar(statement)

    if career is None:
        return None

    return {
        "id": career.id,
        "slug": career.slug,
        "title": career.title,
        "category": career.category,
        "description": career.description,
        "skill_requirements": sorted(
            career.skill_requirements,
            key=lambda item: (
                -item.weight,
                item.skill.name,
            ),
        ),
    }


def list_categories(db: Session):
    """List the available career categories."""

    statement = (
        select(Career.category)
        .distinct()
        .order_by(Career.category)
    )

    return list(db.scalars(statement))


def list_skills(
    db: Session,
    query: str | None = None,
    limit: int = 100,
):
    """Retrieve the standardized skill catalogue."""

    statement = select(Skill)

    if query and query.strip():
        pattern = f"%{escape_search(query.strip())}%"

        statement = statement.where(
            Skill.name.ilike(pattern, escape="\\")
        )

    statement = (
        statement
        .order_by(Skill.name)
        .limit(limit)
    )

    return list(db.scalars(statement))


def list_bookmarks(
    db: Session,
    user_id: UUID,
):
    """Retrieve the current user's bookmarked careers."""

    statement = (
        select(Career)
        .join(
            CareerBookmark,
            CareerBookmark.career_id == Career.id,
        )
        .where(CareerBookmark.user_id == user_id)
        .order_by(
            CareerBookmark.created_at.desc(),
            Career.id,
        )
    )

    return list(db.scalars(statement))


def add_bookmark(
    db: Session,
    user_id: UUID,
    career_id: UUID,
):
    """Save a career without creating duplicate bookmarks."""

    if db.get(Career, career_id) is None:
        return None

    statement = (
        insert(CareerBookmark)
        .values(
            user_id=user_id,
            career_id=career_id,
        )
        .on_conflict_do_nothing(
            index_elements=[
                CareerBookmark.user_id,
                CareerBookmark.career_id,
            ]
        )
    )

    db.execute(statement)
    db.commit()

    return {
        "career_id": career_id,
        "bookmarked": True,
    }


def remove_bookmark(
    db: Session,
    user_id: UUID,
    career_id: UUID,
):
    """Remove a bookmark belonging to the current user."""

    db.execute(
        delete(CareerBookmark).where(
            CareerBookmark.user_id == user_id,
            CareerBookmark.career_id == career_id,
        )
    )

    db.commit()

    return {
        "career_id": career_id,
        "bookmarked": False,
    }
