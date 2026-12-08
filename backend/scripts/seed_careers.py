"""Seed the SkillMirror career knowledge base."""

from sqlalchemy import func, select

from app.data.career_catalog import (
    CAREERS,
    SKILLS,
    CATALOG_VERSION,
    validate_catalog,
)
from app.db.models import Career, Skill, CareerSkill
from app.db.session import get_session_factory


def seed_careers():
    validate_catalog()

    factory = get_session_factory()

    with factory.begin() as db:

        skills = {
            skill.name: skill
            for skill in db.scalars(select(Skill))
        }

        for name, category in SKILLS.items():
            skill = skills.get(name)

            if skill is None:
                skill = Skill(
                    name=name,
                    category=category,
                )

                db.add(skill)
                skills[name] = skill

            else:
                skill.category = category

        db.flush()

        careers = {
            item.slug: item
            for item in db.scalars(select(Career))
        }

        for record in CAREERS:

            item = careers.get(record["slug"])

            if item is None:
                item = Career(
                    slug=record["slug"],
                    title=record["title"],
                    category=record["category"],
                    description=record["description"],
                )

                db.add(item)
                careers[item.slug] = item

            else:
                item.title = record["title"]
                item.category = record["category"]
                item.description = record["description"]

        db.flush()

        mappings = {
            (mapping.career_id, mapping.skill_id): mapping
            for mapping in db.scalars(select(CareerSkill))
        }

        for record in CAREERS:
            item = careers[record["slug"]]

            for skill_name, weight in record["skills"].items():
                skill = skills[skill_name]
                key = (item.id, skill.id)

                mapping = mappings.get(key)

                if mapping is None:
                    mapping = CareerSkill(
                        career_id=item.id,
                        skill_id=skill.id,
                        weight=weight,
                        is_required=weight >= 4,
                    )

                    db.add(mapping)
                    mappings[key] = mapping

                else:
                    mapping.weight = weight
                    mapping.is_required = weight >= 4

        db.flush()

        totals = {
            "careers": db.scalar(
                select(func.count()).select_from(Career)
            ),
            "skills": db.scalar(
                select(func.count()).select_from(Skill)
            ),
            "mappings": db.scalar(
                select(func.count()).select_from(CareerSkill)
            ),
        }

    print(f"[PASS] Catalogue version: {CATALOG_VERSION}")

    for name, count in totals.items():
        print(f"[PASS] Database {name}: {count}")

    print("[PASS] Career catalogue seeded successfully")


if __name__ == "__main__":
    seed_careers()
