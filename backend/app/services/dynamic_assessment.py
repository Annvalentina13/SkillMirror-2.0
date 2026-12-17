"""Hybrid AI and local skill assessment service."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings

from app.schemas.assessment import (
    QuestionRequest,
    AssessmentQuestion,
    AssessmentSubmission,
    AssessmentResult,
)

from app.services.assessment import (
    generate_assessment,
    evaluate_assessment,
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


class AssessmentUnavailableError(RuntimeError):
    """Requested assessment could not be generated."""


def local_fallback(
    request: QuestionRequest,
) -> list[AssessmentQuestion]:

    questions = generate_assessment(request)

    if len(questions) != request.count:

        raise AssessmentUnavailableError(
            "The requested number of questions is "
            "unavailable in the local question bank. "
            "Try fewer questions or enable AI generation."
        )

    return questions


async def generate_dynamic_assessment(
    db: Session,
    user_id: UUID,
    request: QuestionRequest,
    settings: Settings | None = None,
) -> list[AssessmentQuestion]:

    settings = settings or get_settings()

    skills = prepare_skills(request.skills)

    request = request.model_copy(
        update={"skills": skills}
    )

    ai_available = (
        settings.copilot_provider == "groq"
        and settings.groq_api_key is not None
        and bool(
            settings.groq_api_key.get_secret_value()
        )
    )

    if not ai_available or not skills:

        return local_fallback(request)

    generator = QuestionGenerationService(
        settings=settings
    )

    try:

        questions = await generator.generate(
            request,
            "assessment",
        )

    except QuestionGenerationError:

        return local_fallback(request)

    records = save_generated_questions(
        db=db,
        user_id=user_id,
        questions=questions,
        question_type="assessment",
        model=settings.groq_model,
    )

    return [
        to_public_question(record)
        for record in records
    ]


def evaluate_dynamic_assessment(
    db: Session,
    user_id: UUID,
    submission: AssessmentSubmission,
) -> AssessmentResult:

    def lookup(question_id: str) -> dict | None:

        record = get_generated_question(
            db=db,
            user_id=user_id,
            question_id=question_id,
            question_type="assessment",
        )

        if record is None:
            return None

        return to_evaluation_question(record)

    return evaluate_assessment(
        submission,
        question_lookup=lookup,
    )
