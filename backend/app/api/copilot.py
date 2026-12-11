from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser

from app.schemas.copilot import (
    CopilotRequest,
    CopilotResponse,
    CopilotStatus,
)

from app.services.copilot import (
    generate_copilot_response,
    get_copilot_status,
)


router = APIRouter(
    prefix="/copilot",
    tags=["AI Career Copilot"],
)


@router.get(
    "/status",
    response_model=CopilotStatus,
)
def status(user: CurrentUser):

    return get_copilot_status()


async def process_request(
    payload: CopilotRequest,
) -> CopilotResponse:

    try:

        return await generate_copilot_response(
            payload
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


@router.post(
    "/chat",
    response_model=CopilotResponse,
)
async def chat(
    payload: CopilotRequest,
    user: CurrentUser,
):

    return await process_request(payload)


@router.post(
    "/skill-advice",
    response_model=CopilotResponse,
)
async def skill_advice(
    payload: CopilotRequest,
    user: CurrentUser,
):

    request = payload.model_copy(
        update={"mode": "skills"}
    )

    return await process_request(request)


@router.post(
    "/interview-feedback",
    response_model=CopilotResponse,
)
async def interview_feedback(
    payload: CopilotRequest,
    user: CurrentUser,
):

    request = payload.model_copy(
        update={"mode": "interview"}
    )

    return await process_request(request)