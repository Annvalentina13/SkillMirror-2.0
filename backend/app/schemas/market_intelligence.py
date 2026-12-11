from pydantic import BaseModel, Field


class SkillDemand(BaseModel):
    skill: str
    mentions: int
    demand_percent: float


class DistributionItem(BaseModel):
    name: str
    count: int


class SalarySummary(BaseModel):
    currency: str
    observations: int
    average_midpoint: float
    median_midpoint: float
    minimum_reported: float
    maximum_reported: float
    predicted_observations: int


class MarketIntelligenceResult(BaseModel):
    provider: str
    query: str
    country: str
    is_demo: bool

    analyzed_opportunities: int
    total_search_results: int

    top_skills: list[SkillDemand]
    locations: list[DistributionItem]
    employment_types: list[DistributionItem]

    salary_summaries: list[SalarySummary]

    warnings: list[str] = Field(
        default_factory=list
    )