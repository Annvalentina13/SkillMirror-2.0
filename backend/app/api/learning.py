from fastapi import APIRouter, HTTPException

from app.api.dependencies import (
    CurrentUser,
    DatabaseSession,
)

from app.schemas.career import CareerDetail

from app.schemas.learning import (
    CurriculumItem,
    RoadmapRequest,
    CareerRoadmapRequest,
    RoadmapResponse,
)

from app.services.learning import (
    generate_roadmap,
    get_curriculum,
    list_curriculum,
)

from app.services.career import get_career_detail


router = APIRouter(
    prefix="/learning",
    tags=["Learning Roadmap", "Curriculum Lab"],
)


@router.get(
    "/curriculum",
    response_model=list[CurriculumItem],
)
def curriculum(user: CurrentUser):

    return list_curriculum()


@router.get(
    "/curriculum/{skill}",
    response_model=CurriculumItem,
)
def curriculum_detail(
    skill: str,
    user: CurrentUser,
):

    if not skill.strip() or len(skill) > 150:
        raise HTTPException(
            status_code=422,
            detail="Invalid skill name.",
        )

    return get_curriculum(skill)


@router.post(
    "/roadmap",
    response_model=RoadmapResponse,
)
def roadmap(
    payload: RoadmapRequest,
    user: CurrentUser,
):

    try:
        return generate_roadmap(payload)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None


@router.post(
    "/roadmap/career/{slug}",
    response_model=RoadmapResponse,
)
def career_roadmap(
    slug: str,
    payload: CareerRoadmapRequest,
    db: DatabaseSession,
    user: CurrentUser,
):

    career = get_career_detail(db, slug)

    if career is None:
        raise HTTPException(
            status_code=404,
            detail="Career not found.",
        )

    detail = CareerDetail.model_validate(career)

    required_skills = [
        requirement.skill.name
        for requirement in detail.skill_requirements
        if requirement.is_required
    ]

    if not required_skills:
        required_skills = [
            requirement.skill.name
            for requirement in detail.skill_requirements
        ]

    if not required_skills:
        raise HTTPException(
            status_code=422,
            detail="Career has no registered skills.",
        )

    try:
        return generate_roadmap(
            RoadmapRequest(
                career=detail.title,
                existing_skills=payload.existing_skills,
                required_skills=required_skills,
                weekly_hours=payload.weekly_hours,
            )
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None