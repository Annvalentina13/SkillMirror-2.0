"""Skill assessment generation and evaluation."""

from collections.abc import Callable

from app.data.question_bank import QUESTION_BANK as BASE_QUESTION_BANK
from app.data.quantity_question_bank import EXTRA_QUESTIONS

from app.schemas.assessment import (
    QuestionRequest,
    AssessmentQuestion,
    AssessmentSubmission,
    AssessmentResult,
    QuestionFeedback,
)

from app.services.skill_intelligence import canonicalize


QUESTION_BANK = [
    *BASE_QUESTION_BANK,
    *EXTRA_QUESTIONS,
]

QUESTION_INDEX = {
    question["id"]: question
    for question in QUESTION_BANK
}


def select_questions(
    bank: list[dict],
    request: QuestionRequest,
) -> list[dict]:

    skills = {
        canonicalize(skill)
        for skill in request.skills
        if skill.strip()
    }

    results = []
    seen_ids = set()
    seen_prompts = set()

    for question in bank:

        if (
            skills
            and canonicalize(question["skill"])
            not in skills
        ):
            continue

        if (
            request.difficulty != "all"
            and question["difficulty"]
            != request.difficulty
        ):
            continue

        prompt = " ".join(
            question["prompt"].casefold().split()
        )

        if (
            question["id"] in seen_ids
            or prompt in seen_prompts
        ):
            continue

        seen_ids.add(question["id"])
        seen_prompts.add(prompt)

        results.append(question)

    return results[:request.count]


def generate_assessment(
    request: QuestionRequest,
) -> list[AssessmentQuestion]:

    questions = select_questions(
        QUESTION_BANK,
        request,
    )

    return [
        AssessmentQuestion.model_validate(question)
        for question in questions
    ]


def evaluate_assessment(
    submission: AssessmentSubmission,
    question_lookup: Callable[
        [str], dict | None
    ] | None = None,
) -> AssessmentResult:

    feedback = []
    correct_count = 0
    weak_skills = set()

    for question_id, selected in submission.answers.items():

        question = QUESTION_INDEX.get(question_id)

        if question is None and question_lookup is not None:

            question = question_lookup(question_id)

        if question is None:

            raise ValueError(
                f"Unknown question: {question_id}"
            )

        if not 0 <= selected < len(question["options"]):

            raise ValueError(
                f"Invalid answer index for {question_id}"
            )

        correct = (
            selected == question["correct_index"]
        )

        if correct:
            correct_count += 1

        else:
            weak_skills.add(question["skill"])

        feedback.append(
            QuestionFeedback(
                question_id=question_id,
                skill=question["skill"],
                correct=correct,
                selected_index=selected,
                correct_index=question["correct_index"],
                explanation=question["explanation"],
            )
        )

    total = len(feedback)

    return AssessmentResult(
        total_questions=total,
        correct_answers=correct_count,
        incorrect_answers=total - correct_count,
        score_percent=round(
            100 * correct_count / total,
            2,
        ),
        feedback=feedback,
        recommended_skills=sorted(weak_skills),
        warnings=[
            "Scores measure performance on submitted questions.",
            "AI-generated answer keys may contain inaccuracies.",
            "This assessment does not certify professional proficiency.",
        ],
    )
