from collections.abc import Callable

import re

from app.data.question_bank import INTERVIEW_BANK as BASE_INTERVIEW_BANK
from app.data.quantity_question_bank import EXTRA_INTERVIEWS

INTERVIEW_BANK = [*BASE_INTERVIEW_BANK, *EXTRA_INTERVIEWS]

from app.schemas.assessment import (
    QuestionRequest,
    InterviewQuestion,
    InterviewSubmission,
    InterviewFeedback,
)

from app.services.assessment import select_questions


INTERVIEW_INDEX = {
    question["id"]: question
    for question in INTERVIEW_BANK
}


def generate_interview(
    request: QuestionRequest,
) -> list[InterviewQuestion]:

    questions = select_questions(
        INTERVIEW_BANK,
        request,
    )

    return [
        InterviewQuestion.model_validate(question)
        for question in questions
    ]


def contains_concept(
    answer: str,
    concept: str,
) -> bool:

    pattern = (
        r"(?<!\w)"
        + re.escape(concept)
        + r"(?!\w)"
    )

    return bool(
        re.search(
            pattern,
            answer,
            flags=re.IGNORECASE,
        )
    )


def evaluate_interview(
    submission: InterviewSubmission,
    question_lookup: Callable[
        [str], dict | None
    ] | None = None,
) -> InterviewFeedback:

    question = INTERVIEW_INDEX.get(
        submission.question_id
    )

    if question is None and question_lookup is not None:
        question = question_lookup(
            submission.question_id
        )

    if question is None:
        raise ValueError("Unknown interview question.")

    answer = " ".join(
        submission.answer.split()
    )

    if not answer:
        raise ValueError("Answer cannot be blank.")

    matched = []
    missing = []

    for concept in question["concepts"]:

        if contains_concept(answer, concept):
            matched.append(concept)
        else:
            missing.append(concept)

    coverage = round(
        100 * len(matched)
        / len(question["concepts"]),
        2,
    )

    recommendations = [
        f"Review and explain the concept: {concept}."
        for concept in missing
    ]

    if not recommendations:
        recommendations.append(
            "Compare your explanation with the reference answer "
            "and check its technical correctness."
        )

    recommendations.append(
        "Include a practical example where appropriate."
    )

    return InterviewFeedback(
        question_id=question["id"],
        skill=question["skill"],
        concept_coverage_percent=coverage,
        matched_concepts=matched,
        missing_concepts=missing,
        reference_answer=question["reference"],
        recommendations=recommendations,
        warnings=[
            "Feedback is based on keyword concept coverage.",
            "Alternative wording may not be recognized.",
            "Concept coverage does not establish answer correctness.",
            "This is not a professional interview evaluation.",
        ],
    )
