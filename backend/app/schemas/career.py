"""Career Explorer API schemas."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    category: str | None


class CareerSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: SkillResponse
    weight: int
    is_required: bool


class CareerSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title: str
    category: str
    description: str


class CareerDetail(CareerSummary):

    skill_requirements: list[CareerSkillResponse]


class CareerPage(BaseModel):

    items: list[CareerSummary]
    total: int
    page: int
    page_size: int
    total_pages: int


class BookmarkResponse(BaseModel):

    career_id: UUID
    bookmarked: bool

