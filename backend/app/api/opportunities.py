from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser
from app.core.config import get_settings
from app.schemas.opportunity import (
    OpportunitySearch,
    OpportunitySearchResult,
)
from app.services.opportunity import (
    get_opportunity_service,
)
from app.services.providers.base import (
    ProviderConfigurationError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)

from uuid import UUID

from app.api.dependencies import DatabaseSession
from app.schemas.opportunity import Opportunity
from app.services import opportunity_bookmarks

router = APIRouter(
    prefix="/opportunities",
    tags=["Opportunity Hub"],
)


@router.get("/providers")
def providers(user: CurrentUser):

    settings = get_settings()

    return {
        "active_provider": settings.job_provider,
        "is_demo": settings.job_provider == "mock",
        "providers": [
            {
                "name": "mock",
                "configured": True,
                "is_demo": True,
            },
            {
                "name": "adzuna",
                "configured": bool(
                    settings.adzuna_app_id
                    and settings.adzuna_app_key
                    and settings.adzuna_app_key.get_secret_value()
                ),
                "is_demo": False,
            },
        ],
    }


async def search_opportunities(
    payload: OpportunitySearch,
) -> OpportunitySearchResult:

    service = get_opportunity_service()

    try:
        return await service.search(payload)

    except ProviderConfigurationError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from None

    except ProviderRateLimitError as exc:
        raise HTTPException(
            status_code=429,
            detail=str(exc),
        ) from None

    except ProviderUnavailableError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from None


@router.post(
    "/search",
    response_model=OpportunitySearchResult,
)
async def search(
    payload: OpportunitySearch,
    user: CurrentUser,
):
    return await search_opportunities(payload)

@router.post("/bookmarks")
def save_bookmark(
    payload: Opportunity,
    db: DatabaseSession,
    user: CurrentUser,
):

    if len(payload.id) > 255:
        raise HTTPException(
            status_code=422,
            detail="Opportunity ID is too long.",
        )

    if payload.provider not in ("mock", "adzuna"):
        raise HTTPException(
            status_code=422,
            detail="Unsupported provider.",
        )

    return opportunity_bookmarks.add_bookmark(
        db,
        user.id,
        payload,
    )


@router.get("/bookmarks")
def get_bookmarks(
    db: DatabaseSession,
    user: CurrentUser,
):

    return opportunity_bookmarks.list_bookmarks(
        db,
        user.id,
    )


@router.delete("/bookmarks/{bookmark_id}")
def delete_bookmark(
    bookmark_id: UUID,
    db: DatabaseSession,
    user: CurrentUser,
):

    result = opportunity_bookmarks.remove_bookmark(
        db,
        user.id,
        bookmark_id,
    )

    if not result["deleted"]:
        raise HTTPException(
            status_code=404,
            detail="Bookmark not found.",
        )

    return result