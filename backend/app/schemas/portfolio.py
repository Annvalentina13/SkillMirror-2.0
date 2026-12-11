from pydantic import BaseModel, Field


class PortfolioRequest(BaseModel):

    username: str = Field(
        min_length=1,
        max_length=39,
        pattern=r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$",
    )

    max_repositories: int = Field(
        default=30,
        ge=1,
        le=100,
    )


class RepositorySummary(BaseModel):

    name: str
    url: str
    description: str | None = None
    language: str | None = None

    stars: int = 0
    forks: int = 0

    is_fork: bool = False
    archived: bool = False
    has_license: bool = False

    topics: list[str] = Field(
        default_factory=list
    )

    updated_at: str | None = None


class LanguageDistribution(BaseModel):

    language: str
    repositories: int
    percentage: float


class PortfolioResponse(BaseModel):

    username: str
    analyzed_repositories: int
    original_repositories: int
    forked_repositories: int
    archived_repositories: int

    total_stars: int

    description_coverage_percent: float
    license_coverage_percent: float
    topic_coverage_percent: float

    languages: list[LanguageDistribution]
    repositories: list[RepositorySummary]

    recommendations: list[str]
    warnings: list[str]