from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class OpportunitySearch(BaseModel):
    query: str = Field(min_length=2, max_length=150)
    location: str = Field(default="", max_length=150)

    country: Literal[
        "in", "gb", "us", "ca", "au",
        "de", "fr", "sg", "nl", "nz"
    ] = "in"

    employment_type: Literal[
        "all", "full_time", "part_time",
        "contract", "internship"
    ] = "all"

    page: int = Field(default=1, ge=1, le=100)
    page_size: int = Field(default=20, ge=1, le=50)

    skills: list[str] = Field(
        default_factory=list,
        max_length=300
    )


class Opportunity(BaseModel):
    id: str
    provider: str
    title: str
    company: str
    location: str
    country: str

    description: str = ""
    category: str | None = None

    employment_type: str | None = None
    contract_type: str | None = None

    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_is_predicted: bool | None = None

    posted_at: str | None = None
    apply_url: HttpUrl

    required_skills: list[str] = Field(
        default_factory=list
    )

    matched_skills: list[str] = Field(
        default_factory=list
    )

    missing_skills: list[str] = Field(
        default_factory=list
    )

    compatibility_score: float | None = Field(
        default=None,
        ge=0,
        le=100
    )


class OpportunitySearchResult(BaseModel):
    provider: str
    query: str
    country: str

    page: int
    page_size: int
    total_results: int

    opportunities: list[Opportunity]

    warnings: list[str] = Field(
        default_factory=list
    )