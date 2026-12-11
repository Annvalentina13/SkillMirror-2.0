import asyncio

import pytest
from pydantic import ValidationError

from app.schemas.opportunity import OpportunitySearch
from app.services.providers.mock import MockProvider
from app.services.opportunity import OpportunityService
from app.services.market_intelligence import analyze_market


def search(**kwargs):
    request = OpportunitySearch(
        query="Python",
        **kwargs
    )

    return asyncio.run(
        MockProvider().search(request)
    )


def test_search_validation():
    with pytest.raises(ValidationError):
        OpportunitySearch(query="Python", page=0)


def test_mock_search():
    result = search()

    assert result.provider == "mock"
    assert result.total_results > 0
    assert len(result.opportunities) > 0


def test_demo_disclosure():
    result = search()

    assert any(
        "DEMO DATA" in warning
        for warning in result.warnings
    )


def test_location_filter():
    result = search(location="Chennai")

    assert result.opportunities
    assert all(
        job.location == "Chennai"
        for job in result.opportunities
    )


def test_employment_filter():
    result = search(employment_type="internship")

    assert result.opportunities
    assert all(
        job.employment_type == "internship"
        for job in result.opportunities
    )


def test_pagination():
    first = search(page=1, page_size=2)
    second = search(page=2, page_size=2)

    assert len(first.opportunities) == 2
    assert len(second.opportunities) == 2

    first_ids = {
        job.id for job in first.opportunities
    }

    second_ids = {
        job.id for job in second.opportunities
    }

    assert first_ids.isdisjoint(second_ids)


def test_country_filter():
    result = search(country="us")

    assert result.total_results == 0


def test_matching():

    service = OpportunityService(MockProvider())

    result = asyncio.run(
        service.search(
            OpportunitySearch(
                query="Python Backend Developer",
                skills=[
                    "Python",
                    "FastAPI",
                    "Git"
                ]
            )
        )
    )

    job = result.opportunities[0]

    assert job.compatibility_score is not None
    assert 0 < job.compatibility_score <= 100
    assert job.matched_skills


def test_no_user_skills():

    service = OpportunityService(MockProvider())

    result = asyncio.run(
        service.search(
            OpportunitySearch(query="Python")
        )
    )

    assert all(
        job.compatibility_score is None
        for job in result.opportunities
    )


def test_cache_personalization_isolation():

    service = OpportunityService(MockProvider())

    async def run():

        first = await service.search(
            OpportunitySearch(
                query="Python Backend Developer",
                skills=["Python", "Git"]
            )
        )

        second = await service.search(
            OpportunitySearch(
                query="Python Backend Developer",
                skills=["Docker"]
            )
        )

        assert len(service._cache) == 1

        assert (
            first.opportunities[0].matched_skills
            != second.opportunities[0].matched_skills
        )

    asyncio.run(run())


def test_cache_size_limit():

    service = OpportunityService(
        MockProvider(),
        max_entries=2
    )

    async def run():
        for query in ["Python", "React", "SQL"]:
            await service.search(
                OpportunitySearch(query=query)
            )

        assert len(service._cache) == 2

    asyncio.run(run())


def test_market_analysis():

    result = search()
    market = analyze_market(result)

    assert market.is_demo is True
    assert market.analyzed_opportunities > 0
    assert market.top_skills
    assert market.locations

    assert all(
        0 < skill.demand_percent <= 100
        for skill in market.top_skills
    )


def test_salary_analysis():

    result = search()
    market = analyze_market(result)

    assert market.salary_summaries

    for summary in market.salary_summaries:

        assert summary.currency == "INR"
        assert summary.observations > 0

        assert (
            summary.minimum_reported
            <= summary.average_midpoint
            <= summary.maximum_reported
        )


def test_empty_market():

    result = search(country="us")
    market = analyze_market(result)

    assert market.analyzed_opportunities == 0
    assert market.top_skills == []
    assert market.salary_summaries == []


def test_market_duplicate_handling():

    result = search()

    original_count = len(result.opportunities)

    result.opportunities.append(
        result.opportunities[0]
    )

    market = analyze_market(result)

    assert (
        market.analyzed_opportunities
        == original_count
    )