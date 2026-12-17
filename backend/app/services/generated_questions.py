"""Persistence repository for AI-generated learning questions."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.generated_question import GeneratedQuestion

from app.schemas.assessment import (
    AssessmentQuestion,
    InterviewQuestion,
)

from app.schemas.generated_question import (
    GeneratedAssessmentQuestion,
    GeneratedInterviewQuestion,
    QuestionType,
)


def save_generated_questions(
    db: Session,
    user_id: UUID,
    questions: list[
        GeneratedAssessmentQuestion
        | GeneratedInterviewQuestion
    ],
    question_type: QuestionType,
    model: str,
) -> list[GeneratedQuestion]:

    if question_type not in ("assessment", "interview"):
        raise ValueError("Unsupported question type.")

    records = []

    for question in questions:

        if question_type == "assessment":

            if not isinstance(
                question,
                GeneratedAssessmentQuestion,
            ):
                raise ValueError(
                    "Invalid assessment question."
                )

            payload = {
                "options": question.options,
                "correct_index": question.correct_index,
                "explanation": question.explanation,
            }

        else:

            if not isinstance(
                question,
                GeneratedInterviewQuestion,
            ):
                raise ValueError(
                    "Invalid interview question."
                )

            payload = {
                "reference": question.reference,
                "concepts": question.concepts,
            }

        record = GeneratedQuestion(
            user_id=user_id,
            question_type=question_type,
            skill=question.skill,
            difficulty=question.difficulty,
            prompt=question.prompt,
            payload=payload,
            provider="groq",
            model=model,
        )

        records.append(record)

    try:

        db.add_all(records)
        db.flush()
        db.commit()

    except Exception:

        db.rollback()
        raise

    return records


def get_generated_question(
    db: Session,
    user_id: UUID,
    question_id: str,
    question_type: QuestionType,
) -> GeneratedQuestion | None:

    try:
        parsed_id = UUID(question_id)

    except (ValueError, TypeError, AttributeError):
        return None

    statement = select(GeneratedQuestion).where(
        GeneratedQuestion.id == parsed_id,
        GeneratedQuestion.user_id == user_id,
        GeneratedQuestion.question_type == question_type,
    )

    return db.execute(
        statement
    ).scalar_one_or_none()


def to_public_question(
    record: GeneratedQuestion,
) -> AssessmentQuestion | InterviewQuestion:

    common = {
        "id": str(record.id),
        "skill": record.skill,
        "difficulty": record.difficulty,
        "prompt": record.prompt,
    }

    if record.question_type == "assessment":

        return AssessmentQuestion(
            **common,
            options=record.payload["options"],
        )

    if record.question_type == "interview":

        return InterviewQuestion(**common)

    raise ValueError("Unsupported question type.")


def to_evaluation_question(
    record: GeneratedQuestion,
) -> dict:

    common = {
        "id": str(record.id),
        "skill": record.skill,
        "difficulty": record.difficulty,
        "prompt": record.prompt,
    }

    if record.question_type == "assessment":

        return {
            **common,
            "options": record.payload["options"],
            "correct_index": record.payload["correct_index"],
            "explanation": record.payload["explanation"],
        }

    if record.question_type == "interview":

        return {
            **common,
            "reference": record.payload["reference"],
            "concepts": record.payload["concepts"],
        }

    raise ValueError("Unsupported question type.")
