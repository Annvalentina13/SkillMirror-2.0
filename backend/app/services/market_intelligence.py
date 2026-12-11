from collections import Counter, defaultdict
from math import isfinite
from statistics import mean, median

from app.schemas.opportunity import (
    OpportunitySearchResult,
)
from app.schemas.market_intelligence import (
    DistributionItem,
    MarketIntelligenceResult,
    SalarySummary,
    SkillDemand,
)
from app.services.skill_intelligence import extract_skills


def analyze_market(
    result: OpportunitySearchResult
) -> MarketIntelligenceResult:

    # Avoid counting duplicate job records.
    jobs = {
        job.id: job
        for job in result.opportunities
    }.values()

    jobs = list(jobs)
    total = len(jobs)

    skill_counts = Counter()
    location_counts = Counter()
    employment_counts = Counter()

    salary_groups = defaultdict(list)

    for job in jobs:

        skills = job.required_skills or extract_skills(
            f"{job.title}\n{job.description}"
        ).skills

        skill_counts.update(set(skills))

        location_counts[job.location] += 1

        employment_counts[
            job.employment_type or "unspecified"
        ] += 1

        low = job.salary_min
        high = job.salary_max

        if (
            job.salary_currency
            and low is not None
            and high is not None
            and isfinite(low)
            and isfinite(high)
            and 0 <= low <= high
        ):
            salary_groups[job.salary_currency].append(
                (
                    low,
                    high,
                    job.salary_is_predicted is True
                )
            )

    top_skills = [
        SkillDemand(
            skill=skill,
            mentions=count,
            demand_percent=round(
                100 * count / total, 2
            )
        )
        for skill, count in skill_counts.most_common(20)
    ]

    locations = [
        DistributionItem(name=name, count=count)
        for name, count in location_counts.most_common(10)
    ]

    employment_types = [
        DistributionItem(name=name, count=count)
        for name, count in employment_counts.most_common()
    ]

    salaries = []

    for currency, records in sorted(
        salary_groups.items()
    ):

        midpoints = [
            (low + high) / 2
            for low, high, _ in records
        ]

        salaries.append(
            SalarySummary(
                currency=currency,
                observations=len(records),
                average_midpoint=round(
                    mean(midpoints), 2
                ),
                median_midpoint=round(
                    median(midpoints), 2
                ),
                minimum_reported=min(
                    record[0] for record in records
                ),
                maximum_reported=max(
                    record[1] for record in records
                ),
                predicted_observations=sum(
                    record[2] for record in records
                ),
            )
        )

    warnings = list(result.warnings)

    warnings.append(
        "Analytics describe the retrieved sample only, "
        "not the entire employment market."
    )

    warnings.append(
        "Detected skills may omit requirements "
        "outside the existing skill taxonomy."
    )

    warnings.append(
        "Salary summaries may include provider predictions "
        "and are not verified compensation offers."
    )

    return MarketIntelligenceResult(
        provider=result.provider,
        query=result.query,
        country=result.country,
        is_demo=result.provider == "mock",
        analyzed_opportunities=total,
        total_search_results=result.total_results,
        top_skills=top_skills,
        locations=locations,
        employment_types=employment_types,
        salary_summaries=salaries,
        warnings=warnings,
    )