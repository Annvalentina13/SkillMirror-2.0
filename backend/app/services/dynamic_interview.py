"""Hybrid AI and local interview practice service."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings

from app.schemas.assessment import (
    QuestionRequest,
    InterviewQuestion,
    InterviewSubmission,
)

from app.schemas.interview_ai import (
    EnhancedInterviewFeedback,
)

from app.services.interview import (
    INTERVIEW_INDEX,
    generate_interview,
    evaluate_interview,
)

from app.services.question_generation import (
    QuestionGenerationService,
    QuestionGenerationError,
    prepare_skills,
)

from app.services.generated_questions import (
    save_generated_questions,
    get_generated_question,
    to_public_question,
    to_evaluation_question,
)

from app.services.interview_evaluation import (
    evaluate_semantically,
)


class InterviewUnavailableError(RuntimeError):
    """Requested interview questions are unavailable."""


def ai_available(settings: Settings) -> bool:

    return (
        settings.copilot_provider == "groq"
        and settings.groq_api_key is not None
        and bool(
            settings.groq_api_key.get_secret_value()
        )
    )


def local_fallback(
    request: QuestionRequest,
) -> list[InterviewQuestion]:

    questions = generate_interview(request)

    if len(questions) != request.count:

        raise InterviewUnavailableError(
            "The requested number of interview questions "
            "is unavailable in the local question bank. "
            "Try fewer questions or enable AI generation."
        )

    return questions


async def generate_dynamic_interview(
    db: Session,
    user_id: UUID,
    request: QuestionRequest,
    settings: Settings | None = None,
) -> list[InterviewQuestion]:

    settings = settings or get_settings()

    skills = prepare_skills(request.skills)

    request = request.model_copy(
        update={"skills": skills}
    )

    if not ai_available(settings) or not skills:
        return local_fallback(request)

    generator = QuestionGenerationService(
        settings=settings
    )

    try:

        questions = await generator.generate(
            request,
            "interview",
        )

    except QuestionGenerationError:

        return local_fallback(request)

    records = save_generated_questions(
        db=db,
        user_id=user_id,
        questions=questions,
        question_type="interview",
        model=settings.groq_model,
    )

    return [
        to_public_question(record)
        for record in records
    ]


async def evaluate_dynamic_interview(
    db: Session,
    user_id: UUID,
    submission: InterviewSubmission,
    settings: Settings | None = None,
) -> EnhancedInterviewFeedback:

    settings = settings or get_settings()

    question = INTERVIEW_INDEX.get(
        submission.question_id
    )

    if question is None:

        record = get_generated_question(
            db=db,
            user_id=user_id,
            question_id=submission.question_id,
            question_type="interview",
        )

        if record is None:
            raise ValueError(
                "Unknown interview question."
            )

        question = to_evaluation_question(record)

    baseline = evaluate_interview(
        submission,
        question_lookup=lambda _: question,
    )

    result = EnhancedInterviewFeedback(
        **baseline.model_dump()
    )

    if not ai_available(settings):

        return result

    semantic = await evaluate_semantically(
        settings=settings,
        question=question,
        answer=submission.answer,
    )

    if semantic is None:

        return result.model_copy(
            update={
                "warnings": [
                    *result.warnings,
                    "AI evaluation unavailable. "
                    "Keyword feedback was used.",
                ]
            }
        )

    return result.model_copy(
        update={
            "evaluation_mode": "semantic",
            "semantic_evaluation": semantic,
            "overall_score": semantic.overall_score,
            "warnings": [
                "Concept coverage remains a keyword-based metric.",
                "Semantic feedback is AI-generated and may contain errors.",
                "This is educational practice feedback, "
                "not a professional interview evaluation.",
            ],
        }
    )
