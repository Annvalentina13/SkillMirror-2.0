"""Career Explorer API endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from app.api.dependencies import (
    DatabaseSession,
    CurrentUser,
)
from app.schemas.career import (
    CareerSummary,
    CareerDetail,
    CareerPage,
    SkillResponse,
    BookmarkResponse,
)
from app.services import career as service


router = APIRouter(
    prefix="/careers",
    tags=["Career Explorer"],
)


@router.get("", response_model=CareerPage)
def search(
    db: DatabaseSession,
    q: Annotated[
        str | None,
        Query(max_length=100),
    ] = None,
    category: Annotated[
        str | None,
        Query(max_length=100),
    ] = None,
    skill: Annotated[
        str | None,
        Query(max_length=150),
    ] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 10,
):
    """Search, filter and paginate technology careers."""

    return service.search_careers(
        db=db,
        query=q,
        category=category,
        skill=skill,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/categories",
    response_model=list[str],
)
def categories(db: DatabaseSession):
    """List available career categories."""

    return service.list_categories(db)


@router.get(
    "/skills",
    response_model=list[SkillResponse],
)
def skills(
    db: DatabaseSession,
    q: Annotated[
        str | None,
        Query(max_length=100),
    ] = None,
    limit: Annotated[
        int,
        Query(ge=1, le=250),
    ] = 100,
):
    """Search standardized skills."""

    return service.list_skills(db, q, limit)


@router.get(
    "/bookmarks",
    response_model=list[CareerSummary],
)
def bookmarks(
    db: DatabaseSession,
    current_user: CurrentUser,
):
    """List the current user's saved careers."""

    return service.list_bookmarks(
        db,
        current_user.id,
    )


@router.put(
    "/bookmarks/{career_id}",
    response_model=BookmarkResponse,
)
def bookmark(
    career_id: UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
):
    """Bookmark a career."""

    result = service.add_bookmark(
        db,
        current_user.id,
        career_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Career not found",
        )

    return result


@router.delete(
    "/bookmarks/{career_id}",
    response_model=BookmarkResponse,
)
def unbookmark(
    career_id: UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
):
    """Remove a career bookmark."""

    return service.remove_bookmark(
        db,
        current_user.id,
        career_id,
    )


@router.get(
    "/{slug}",
    response_model=CareerDetail,
)
def detail(
    slug: str,
    db: DatabaseSession,
):
    """Retrieve a career and its skill requirements."""

    result = service.get_career_detail(db, slug)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Career not found",
        )

    return result
