"""Authenticated interview practice API."""

from fastapi import APIRouter, HTTPException

from app.api.dependencies import (
    CurrentUser,
    DatabaseSession,
)

from app.schemas.assessment import (
    QuestionRequest,
    InterviewQuestion,
    InterviewSubmission,
)

from app.schemas.interview_ai import (
    EnhancedInterviewFeedback,
)

from app.services.dynamic_interview import (
    generate_dynamic_interview,
    evaluate_dynamic_interview,
    InterviewUnavailableError,
)


router = APIRouter(
    prefix="/interviews",
    tags=["Interview Lab"],
)


@router.post(
    "/generate",
    response_model=list[InterviewQuestion],
)
async def generate(
    payload: QuestionRequest,
    db: DatabaseSession,
    user: CurrentUser,
):

    try:

        return await generate_dynamic_interview(
            db=db,
            user_id=user.id,
            request=payload,
        )

    except InterviewUnavailableError as exc:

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
    response_model=EnhancedInterviewFeedback,
)
async def evaluate(
    payload: InterviewSubmission,
    db: DatabaseSession,
    user: CurrentUser,
):

    try:

        return await evaluate_dynamic_interview(
            db=db,
            user_id=user.id,
            submission=payload,
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None
