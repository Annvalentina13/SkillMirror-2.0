from typing import Literal

from pydantic import BaseModel, Field


Difficulty = Literal[
    "all",
    "beginner",
    "intermediate",
    "advanced",
]


class QuestionRequest(BaseModel):

    skills: list[str] = Field(
        default_factory=list,
        max_length=30,
    )

    difficulty: Difficulty = "all"

    count: int = Field(
        default=10,
        ge=1,
        le=25,
    )


class AssessmentQuestion(BaseModel):

    id: str
    skill: str
    difficulty: str
    prompt: str
    options: list[str]


class AssessmentSubmission(BaseModel):

    answers: dict[str, int] = Field(
        min_length=1,
        max_length=25,
    )


class QuestionFeedback(BaseModel):

    question_id: str
    skill: str
    correct: bool
    selected_index: int
    correct_index: int
    explanation: str


class AssessmentResult(BaseModel):

    total_questions: int
    correct_answers: int
    incorrect_answers: int
    score_percent: float

    feedback: list[QuestionFeedback]

    recommended_skills: list[str]
    warnings: list[str]


class InterviewQuestion(BaseModel):

    id: str
    skill: str
    difficulty: str
    prompt: str


class InterviewSubmission(BaseModel):

    question_id: str = Field(
        min_length=1,
        max_length=100,
    )

    answer: str = Field(
        min_length=1,
        max_length=10000,
    )


class InterviewFeedback(BaseModel):

    question_id: str
    skill: str

    concept_coverage_percent: float

    matched_concepts: list[str]
    missing_concepts: list[str]

    reference_answer: str
    recommendations: list[str]
    warnings: list[str]