from collections import OrderedDict
from functools import lru_cache
from time import monotonic

from app.core.config import get_settings
from app.schemas.opportunity import (
    Opportunity,
    OpportunitySearch,
    OpportunitySearchResult,
)
from app.services.providers.base import OpportunityProvider
from app.services.providers.mock import MockProvider
from app.services.providers.adzuna import AdzunaProvider
from app.services.skill_intelligence import (
    extract_skills,
    analyze_gap,
)


def enrich_opportunity(
    opportunity: Opportunity,
    user_skills: list[str]
) -> Opportunity:

    result = opportunity.model_copy(deep=True)

    extraction = extract_skills(
        f"{result.title}\n{result.description}"
    )

    result.required_skills = extraction.skills

    if not result.required_skills or not user_skills:
        result.compatibility_score = None
        return result

    gap = analyze_gap(
        user_skills,
        result.required_skills
    )

    result.matched_skills = gap.matched
    result.missing_skills = gap.missing
    result.compatibility_score = gap.readiness_percent

    return result


class OpportunityService:

    def __init__(
        self,
        provider: OpportunityProvider,
        cache_ttl: int = 300,
        max_entries: int = 128
    ):
        self.provider = provider
        self.cache_ttl = cache_ttl
        self.max_entries = max_entries
        self._cache = OrderedDict()

    def _cache_key(
        self,
        request: OpportunitySearch
    ) -> str:

        # Personal skills must not affect the raw job cache.
        raw_request = request.model_copy(
            update={"skills": []}
        )

        return (
            f"{self.provider.name}:"
            f"{raw_request.model_dump_json()}"
        )

    def clear_cache(self):
        self._cache.clear()

    async def search(
        self,
        request: OpportunitySearch
    ) -> OpportunitySearchResult:

        key = self._cache_key(request)
        now = monotonic()
        cached = self._cache.get(key)

        if (
            cached is not None
            and cached[0] > now
        ):
            self._cache.move_to_end(key)
            result = cached[1].model_copy(deep=True)

        else:
            self._cache.pop(key, None)

            raw_request = request.model_copy(
                update={"skills": []}
            )

            result = await self.provider.search(
                raw_request
            )

            if self.cache_ttl > 0:

                self._cache[key] = (
                    monotonic() + self.cache_ttl,
                    result.model_copy(deep=True)
                )

                self._cache.move_to_end(key)

                while len(self._cache) > self.max_entries:
                    self._cache.popitem(last=False)

        result.opportunities = [
            enrich_opportunity(job, request.skills)
            for job in result.opportunities
        ]

        if request.skills:
            result.opportunities.sort(
                key=lambda job: (
                    job.compatibility_score
                    if job.compatibility_score is not None
                    else -1
                ),
                reverse=True
            )

        result.warnings.append(
            "Compatibility measures detected skill overlap, "
            "not hiring probability."
        )

        return result


@lru_cache(maxsize=1)
def get_opportunity_service() -> OpportunityService:

    settings = get_settings()

    if settings.job_provider == "adzuna":
        provider = AdzunaProvider(settings)
    else:
        provider = MockProvider()

    return OpportunityService(
        provider=provider,
        cache_ttl=settings.job_api_cache_ttl,
        max_entries=settings.job_api_cache_max_entries,
    )