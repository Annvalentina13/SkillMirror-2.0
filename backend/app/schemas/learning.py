from pydantic import BaseModel, Field


class RoadmapRequest(BaseModel):

    career: str = Field(
        min_length=1,
        max_length=150,
    )

    existing_skills: list[str] = Field(
        default_factory=list,
        max_length=300,
    )

    required_skills: list[str] = Field(
        min_length=1,
        max_length=100,
    )

    weekly_hours: int = Field(
        default=7,
        ge=1,
        le=40,
    )


class CareerRoadmapRequest(BaseModel):

    existing_skills: list[str] = Field(
        default_factory=list,
        max_length=300,
    )

    weekly_hours: int = Field(
        default=7,
        ge=1,
        le=40,
    )


class CurriculumItem(BaseModel):

    skill: str
    estimated_hours: int
    prerequisites: list[str]

    topics: list[str]
    practical_project: str
    recommended_resource: str

    is_curated: bool


class RoadmapItem(CurriculumItem):

    order: int
    start_week: int
    end_week: int
    is_prerequisite: bool


class RoadmapResponse(BaseModel):

    career: str

    matched_skills: list[str]
    missing_skills: list[str]

    readiness_percent: float

    weekly_hours: int
    estimated_total_hours: int
    estimated_total_weeks: int

    roadmap: list[RoadmapItem]

    warnings: list[str] = Field(
        default_factory=list
    )