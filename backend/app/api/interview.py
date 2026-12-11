from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser

from app.schemas.assessment import (
    QuestionRequest,
    InterviewQuestion,
    InterviewSubmission,
    InterviewFeedback,
)

from app.services.interview import (
    generate_interview,
    evaluate_interview,
)


router = APIRouter(
    prefix="/interviews",
    tags=["Interview Lab"],
)


@router.post(
    "/generate",
    response_model=list[InterviewQuestion],
)
def generate(
    payload: QuestionRequest,
    user: CurrentUser,
):

    return generate_interview(payload)


@router.post(
    "/evaluate",
    response_model=InterviewFeedback,
)
def evaluate(
    payload: InterviewSubmission,
    user: CurrentUser,
):

    try:
        return evaluate_interview(payload)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None