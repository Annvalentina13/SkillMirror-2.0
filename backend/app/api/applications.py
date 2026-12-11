from uuid import UUID

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
)

from app.api.dependencies import (
    CurrentUser,
    DatabaseSession,
)

from app.schemas.applications import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    ApplicationStatistics,
    ApplicationStatus,
)

from app.services import applications as service


router = APIRouter(
    prefix="/applications",
    tags=["Application Tracker"],
)


@router.post(
    "",
    response_model=ApplicationResponse,
    status_code=201,
)
def create(
    payload: ApplicationCreate,
    db: DatabaseSession,
    user: CurrentUser,
):

    return service.create_application(
        db, user.id, payload
    )


@router.get(
    "",
    response_model=list[ApplicationResponse],
)
def list_all(
    db: DatabaseSession,
    user: CurrentUser,
    status: ApplicationStatus | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):

    return service.list_applications(
        db, user.id, status, offset, limit
    )


@router.get(
    "/statistics",
    response_model=ApplicationStatistics,
)
def statistics(
    db: DatabaseSession,
    user: CurrentUser,
):

    return service.get_statistics(
        db, user.id
    )


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def detail(
    application_id: UUID,
    db: DatabaseSession,
    user: CurrentUser,
):

    result = service.get_application(
        db, user.id, application_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    return result


@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def update(
    application_id: UUID,
    payload: ApplicationUpdate,
    db: DatabaseSession,
    user: CurrentUser,
):

    try:

        result = service.update_application(
            db,
            user.id,
            application_id,
            payload,
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    return result


@router.delete("/{application_id}")
def delete(
    application_id: UUID,
    db: DatabaseSession,
    user: CurrentUser,
):

    deleted = service.delete_application(
        db, user.id, application_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    return {"deleted": True}