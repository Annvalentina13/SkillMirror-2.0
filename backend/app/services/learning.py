from math import ceil

from app.data.learning_catalog import LEARNING_CATALOG

from app.schemas.learning import (
    CurriculumItem,
    RoadmapItem,
    RoadmapRequest,
    RoadmapResponse,
)

from app.services.skill_intelligence import (
    canonicalize,
    analyze_gap,
)


CATALOG_INDEX = {
    canonicalize(skill): skill
    for skill in LEARNING_CATALOG
}


def clean_skills(values: list[str]) -> list[str]:

    result = {}

    for value in values:

        value = value.strip()

        if not value:
            continue

        key = canonicalize(value)

        result.setdefault(
            key,
            CATALOG_INDEX.get(key, key),
        )

    return list(result.values())


def get_curriculum(skill: str) -> CurriculumItem:

    key = canonicalize(skill)

    name = CATALOG_INDEX.get(
        key, skill.strip()
    )

    data = LEARNING_CATALOG.get(name)

    if data is None:

        return CurriculumItem(
            skill=name,
            estimated_hours=12,
            prerequisites=[],
            topics=[
                f"Fundamentals of {name}",
                "Core concepts",
                "Practical exercises",
                "Applied project",
            ],
            practical_project=(
                f"Build a small project using {name}."
            ),
            recommended_resource=(
                "Find official documentation "
                "or reputable learning materials."
            ),
            is_curated=False,
        )

    return CurriculumItem(
        skill=name,
        estimated_hours=data["hours"],
        prerequisites=data["prerequisites"],
        topics=data["topics"],
        practical_project=data["project"],
        recommended_resource=data["resource"],
        is_curated=True,
    )


def list_curriculum() -> list[CurriculumItem]:

    return [
        get_curriculum(skill)
        for skill in sorted(
            LEARNING_CATALOG,
            key=str.casefold,
        )
    ]


def generate_roadmap(
    request: RoadmapRequest
) -> RoadmapResponse:

    if not request.career.strip():
        raise ValueError("Career cannot be blank.")

    required = clean_skills(
        request.required_skills
    )

    existing = clean_skills(
        request.existing_skills
    )

    if not required:
        raise ValueError(
            "At least one required skill is needed."
        )

    gap = analyze_gap(existing, required)

    known = {
        canonicalize(skill)
        for skill in existing
    }

    required_keys = {
        canonicalize(skill)
        for skill in required
    }

    visiting = set()
    completed = set(known)

    ordered = []

    def visit(skill: str):

        key = canonicalize(skill)

        if key in completed:
            return

        if key in visiting:
            raise ValueError(
                f"Circular prerequisite detected: {skill}"
            )

        visiting.add(key)

        curriculum = get_curriculum(skill)

        for prerequisite in curriculum.prerequisites:
            visit(prerequisite)

        visiting.remove(key)
        completed.add(key)

        ordered.append(curriculum)

    for skill in gap.missing:
        visit(skill)

    roadmap = []
    elapsed_hours = 0
    weekly_hours = request.weekly_hours

    for position, curriculum in enumerate(
        ordered, start=1
    ):

        start_week = (
            elapsed_hours // weekly_hours
        ) + 1

        elapsed_hours += curriculum.estimated_hours

        end_week = ceil(
            elapsed_hours / weekly_hours
        )

        roadmap.append(
            RoadmapItem(
                **curriculum.model_dump(),
                order=position,
                start_week=start_week,
                end_week=end_week,
                is_prerequisite=(
                    canonicalize(curriculum.skill)
                    not in required_keys
                ),
            )
        )

    warnings = [
        "Learning durations are planning estimates.",
        "Readiness measures self-reported skill overlap, "
        "not verified proficiency or employability.",
        "The schedule does not guarantee career readiness.",
    ]

    if any(
        not item.is_curated
        for item in roadmap
    ):
        warnings.append(
            "Some skills use generic learning templates "
            "instead of curated curricula."
        )

    return RoadmapResponse(
        career=request.career.strip(),
        matched_skills=gap.matched,
        missing_skills=gap.missing,
        readiness_percent=gap.readiness_percent,
        weekly_hours=weekly_hours,
        estimated_total_hours=elapsed_hours,
        estimated_total_weeks=ceil(
            elapsed_hours / weekly_hours
        ),
        roadmap=roadmap,
        warnings=warnings,
    )