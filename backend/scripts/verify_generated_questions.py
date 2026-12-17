"""Verify generated-question persistence and ownership."""

from uuid import uuid4

from sqlalchemy import select, delete, text

from app.db.session import get_session_factory
from app.db.models import User
from app.db.generated_question import GeneratedQuestion

from app.schemas.generated_question import (
    GeneratedAssessmentQuestion,
    GeneratedInterviewQuestion,
)

from app.schemas.assessment import (
    AssessmentSubmission,
    InterviewSubmission,
)

from app.services.generated_questions import (
    save_generated_questions,
    get_generated_question,
    to_public_question,
    to_evaluation_question,
)

from app.services.dynamic_assessment import (
    evaluate_dynamic_assessment,
)

from app.services.interview import evaluate_interview


def passed(message):
    print(f"[PASS] {message}")


def main():

    factory = get_session_factory()

    owner_id = uuid4()
    other_id = uuid4()

    assessment_id = None
    interview_id = None
    checks = 0
    accounts_created = False

    assessment = GeneratedAssessmentQuestion(
        skill="Kubernetes",
        difficulty="beginner",
        prompt="What is the smallest deployable unit in Kubernetes?",
        options=[
            "Pod",
            "Node",
            "Service",
            "Cluster",
        ],
        correct_index=0,
        explanation="A Pod is the smallest deployable unit.",
    )

    interview = GeneratedInterviewQuestion(
        skill="Kubernetes",
        difficulty="beginner",
        prompt="Explain the purpose of Kubernetes Pods.",
        reference=(
            "Pods are deployable units containing "
            "one or more containers."
        ),
        concepts=[
            "containers",
            "deployable",
        ],
    )

    try:

        with factory() as db:

            identity = db.execute(
                text("SELECT current_database(), current_user")
            ).one()

            assert identity[0] == "skillmirror_dev"
            assert identity[1] == "skillmirror_dev_app"

            passed("Correct development database and role")
            checks += 1

            db.add_all([
                User(
                    id=owner_id,
                    email=f"validation-{owner_id}@example.invalid",
                    password_hash="disabled-validation-account",
                    is_active=False,
                ),
                User(
                    id=other_id,
                    email=f"validation-{other_id}@example.invalid",
                    password_hash="disabled-validation-account",
                    is_active=False,
                ),
            ])

            db.commit()
            accounts_created = True

            passed("Temporary inactive test accounts created")
            checks += 1

            records = save_generated_questions(
                db,
                owner_id,
                [assessment],
                "assessment",
                "validation-model",
            )

            assessment_id = str(records[0].id)

            passed("Assessment question persisted")
            checks += 1

            records = save_generated_questions(
                db,
                owner_id,
                [interview],
                "interview",
                "validation-model",
            )

            interview_id = str(records[0].id)

            passed("Interview question persisted")
            checks += 1

        # Reopen a separate database session.

        with factory() as db:

            assessment_record = get_generated_question(
                db,
                owner_id,
                assessment_id,
                "assessment",
            )

            assert assessment_record is not None

            passed("Assessment recovered in new database session")
            checks += 1

            interview_record = get_generated_question(
                db,
                owner_id,
                interview_id,
                "interview",
            )

            assert interview_record is not None

            passed("Interview recovered in new database session")
            checks += 1

            public = to_public_question(
                assessment_record
            ).model_dump()

            assert "correct_index" not in public
            assert "explanation" not in public
            assert "payload" not in public

            passed("Assessment answer key remains private")
            checks += 1

            public = to_public_question(
                interview_record
            ).model_dump()

            assert "reference" not in public
            assert "concepts" not in public

            passed("Interview reference answer remains private")
            checks += 1

            assert get_generated_question(
                db,
                other_id,
                assessment_id,
                "assessment",
            ) is None

            passed("Cross-user assessment lookup rejected")
            checks += 1

            assert get_generated_question(
                db,
                other_id,
                interview_id,
                "interview",
            ) is None

            passed("Cross-user interview lookup rejected")
            checks += 1

            assert get_generated_question(
                db,
                owner_id,
                assessment_id,
                "interview",
            ) is None

            passed("Question-type mismatch rejected")
            checks += 1

            result = evaluate_dynamic_assessment(
                db,
                owner_id,
                AssessmentSubmission(
                    answers={assessment_id: 0}
                ),
            )

            assert result.score_percent == 100

            passed("Persistent assessment evaluated correctly")
            checks += 1

            try:

                evaluate_dynamic_assessment(
                    db,
                    other_id,
                    AssessmentSubmission(
                        answers={assessment_id: 0}
                    ),
                )

            except ValueError:
                passed("Cross-user assessment evaluation rejected")
                checks += 1

            else:
                raise AssertionError(
                    "Cross-user evaluation was allowed."
                )

            result = evaluate_interview(
                InterviewSubmission(
                    question_id=interview_id,
                    answer=(
                        "Pods are deployable units "
                        "containing containers."
                    ),
                ),
                question_lookup=lambda _: (
                    to_evaluation_question(interview_record)
                ),
            )

            assert result.concept_coverage_percent == 100

            passed("Persistent interview evaluated correctly")
            checks += 1

    finally:

        if accounts_created:

            with factory() as db:

                db.execute(
                    delete(User).where(
                        User.id.in_([owner_id, other_id])
                    )
                )

                db.commit()

                remaining = db.execute(
                    select(GeneratedQuestion).where(
                        GeneratedQuestion.user_id.in_(
                            [owner_id, other_id]
                        )
                    )
                ).scalars().all()

                assert not remaining

                passed("Cascade deletion and test data cleanup")
                checks += 1

    print(f"\nTOTAL CHECKS PASSED: {checks}")
    print("DATABASE INTEGRATION VALIDATION PASSED")


if __name__ == "__main__":
    main()
