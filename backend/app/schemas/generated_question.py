"""Validation schemas for AI-generated learning questions."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)


GeneratedDifficulty = Literal[
    "beginner",
    "intermediate",
    "advanced",
]

QuestionType = Literal[
    "assessment",
    "interview",
]

SkillText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=150,
    ),
]

PromptText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=10,
        max_length=2000,
    ),
]

OptionText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=500,
    ),
]

ExplanationText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=10,
        max_length=3000,
    ),
]

ConceptText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=100,
    ),
]


def normalize_text(value: str) -> str:
    """Normalize text for duplicate detection."""

    return " ".join(value.casefold().split())


class GeneratedQuestionBase(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    skill: SkillText
    difficulty: GeneratedDifficulty
    prompt: PromptText


class GeneratedAssessmentQuestion(
    GeneratedQuestionBase
):

    options: list[OptionText] = Field(
        min_length=4,
        max_length=4,
    )

    correct_index: int = Field(
        ge=0,
        le=3,
    )

    explanation: ExplanationText

    @model_validator(mode="after")
    def validate_options(self):

        normalized = [
            normalize_text(option)
            for option in self.options
        ]

        if len(set(normalized)) != len(normalized):
            raise ValueError(
                "Assessment options must be unique."
            )

        return self


class GeneratedInterviewQuestion(
    GeneratedQuestionBase
):

    reference: ExplanationText

    concepts: list[ConceptText] = Field(
        min_length=2,
        max_length=10,
    )

    @model_validator(mode="after")
    def validate_concepts(self):

        normalized = [
            normalize_text(concept)
            for concept in self.concepts
        ]

        if len(set(normalized)) != len(normalized):
            raise ValueError(
                "Interview concepts must be unique."
            )

        return self


class GeneratedAssessmentBatch(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    questions: list[GeneratedAssessmentQuestion] = Field(
        min_length=1,
        max_length=5,
    )


class GeneratedInterviewBatch(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    questions: list[GeneratedInterviewQuestion] = Field(
        min_length=1,
        max_length=5,
    )
