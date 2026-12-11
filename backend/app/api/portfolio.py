from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser

from app.schemas.portfolio import (
    PortfolioRequest,
    PortfolioResponse,
)

from app.services.portfolio import analyze_portfolio

from app.services.providers.github import (
    GitHubNotFoundError,
    GitHubRateLimitError,
    GitHubUnavailableError,
)


router = APIRouter(
    prefix="/portfolio",
    tags=["GitHub Portfolio Analyser"],
)


@router.post(
    "/analyze",
    response_model=PortfolioResponse,
)
async def analyze(
    payload: PortfolioRequest,
    user: CurrentUser,
):

    try:

        return await analyze_portfolio(payload)

    except GitHubNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from None

    except GitHubRateLimitError as exc:

        raise HTTPException(
            status_code=429,
            detail=str(exc),
        ) from None

    except GitHubUnavailableError as exc:

        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from None