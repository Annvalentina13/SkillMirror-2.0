from fastapi import APIRouter

from app.api.dependencies import CurrentUser
from app.api.opportunities import search_opportunities
from app.schemas.opportunity import OpportunitySearch
from app.schemas.market_intelligence import (
    MarketIntelligenceResult,
)
from app.services.market_intelligence import (
    analyze_market,
)

router = APIRouter(
    prefix="/market",
    tags=["Market Intelligence"],
)


@router.post(
    "/analyze",
    response_model=MarketIntelligenceResult,
)
async def analyze(
    payload: OpportunitySearch,
    user: CurrentUser,
):

    # Market analytics do not require personal skills.
    market_request = payload.model_copy(
        update={"skills": []}
    )

    result = await search_opportunities(
        market_request
    )

    return analyze_market(result)