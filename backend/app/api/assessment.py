from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser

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


router = APIRouter(
    prefix="/assessments",
    tags=["Skill Assessments"],
)


@router.post(
    "/generate",
    response_model=list[AssessmentQuestion],
)
def generate(
    payload: QuestionRequest,
    user: CurrentUser,
):

    return generate_assessment(payload)


@router.post(
    "/evaluate",
    response_model=AssessmentResult,
)
def evaluate(
    payload: AssessmentSubmission,
    user: CurrentUser,
):

    try:
        return evaluate_assessment(payload)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None