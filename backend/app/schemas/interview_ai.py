"""Structured AI interview evaluation schemas."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

from app.schemas.assessment import InterviewFeedback


Score = Annotated[
    int,
    Field(ge=0, le=100),
]

FeedbackText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=1500,
    ),
]


class SemanticInterviewEvaluation(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    correctness: Score
    completeness: Score
    relevance: Score
    clarity: Score

    strengths: list[FeedbackText] = Field(
        max_length=5,
    )

    improvements: list[FeedbackText] = Field(
        max_length=5,
    )

    summary: FeedbackText

    @property
    def overall_score(self) -> float:

        return round(
            self.correctness * 0.40
            + self.completeness * 0.30
            + self.relevance * 0.20
            + self.clarity * 0.10,
            2,
        )


class EnhancedInterviewFeedback(InterviewFeedback):

    evaluation_mode: Literal[
        "keyword",
        "semantic",
    ] = "keyword"

    semantic_evaluation: (
        SemanticInterviewEvaluation | None
    ) = None

    overall_score: float | None = Field(
        default=None,
        ge=0,
        le=100,
    )
