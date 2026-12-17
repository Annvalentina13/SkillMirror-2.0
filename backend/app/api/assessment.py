"""Authenticated skill assessment API."""

from fastapi import APIRouter, HTTPException

from app.api.dependencies import (
    CurrentUser,
    DatabaseSession,
)

from app.schemas.assessment import (
    QuestionRequest,
    AssessmentQuestion,
    AssessmentSubmission,
    AssessmentResult,
)

from app.services.dynamic_assessment import (
    generate_dynamic_assessment,
    evaluate_dynamic_assessment,
    AssessmentUnavailableError,
)


router = APIRouter(
    prefix="/assessments",
    tags=["Skill Assessments"],
)


@router.post(
    "/generate",
    response_model=list[AssessmentQuestion],
)
async def generate(
    payload: QuestionRequest,
    db: DatabaseSession,
    user: CurrentUser,
):

    try:

        return await generate_dynamic_assessment(
            db=db,
            user_id=user.id,
            request=payload,
        )

    except AssessmentUnavailableError as exc:

        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from None

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


@router.post(
    "/evaluate",
    response_model=AssessmentResult,
)
def evaluate(
    payload: AssessmentSubmission,
    db: DatabaseSession,
    user: CurrentUser,
):

    try:

        return evaluate_dynamic_assessment(
            db=db,
            user_id=user.id,
            submission=payload,
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None
