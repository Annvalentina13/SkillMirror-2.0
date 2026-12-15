from typing import Literal

from pydantic import BaseModel, Field


class CopilotRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=4000,
    )

    target_career: str = Field(
        default="",
        max_length=150,
    )

    existing_skills: list[str] = Field(
        default_factory=list,
        max_length=100,
    )

    required_skills: list[str] = Field(
        default_factory=list,
        max_length=100,
    )

    mode: Literal[
        "general",
        "career",
        "skills",
        "resume",
        "interview",
        "portfolio",
        "learning",
    ] = "general"

    allow_external_ai: bool = False


class CopilotResponse(BaseModel):

    provider: str
    model: str | None = None

    answer: str

    ai_generated: bool

    finish_reason: str | None = None
    truncated: bool = False

    matched_skills: list[str] = Field(
        default_factory=list
    )

    missing_skills: list[str] = Field(
        default_factory=list
    )

    readiness_percent: float | None = None

    recommendations: list[str] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )


class CopilotStatus(BaseModel):

    active_provider: str

    external_ai_configured: bool

    model: str | None = None

    local_guidance_available: bool = True
