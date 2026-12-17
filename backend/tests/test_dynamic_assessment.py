"""Tests for hybrid skill assessment integration."""

import asyncio

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from pydantic import SecretStr

from app.schemas.assessment import (
    QuestionRequest,
    AssessmentSubmission,
)

from app.schemas.generated_question import (
    GeneratedAssessmentQuestion,
)

from app.services.dynamic_assessment import (
    generate_dynamic_assessment,
    evaluate_dynamic_assessment,
    AssessmentUnavailableError,
)

from app.services.question_generation import (
    QuestionGenerationError,
)


def settings(provider="local"):

    return SimpleNamespace(
        copilot_provider=provider,
        groq_api_key=(
            SecretStr("test-key")
            if provider == "groq"
            else None
        ),
        groq_model="test-model",
    )


def generated_record(owner):

    return SimpleNamespace(
        id=uuid4(),
        user_id=owner,
        question_type="assessment",
        skill="Kubernetes",
        difficulty="beginner",
        prompt="What is a Kubernetes Pod?",
        payload={
            "options": [
                "Deployable unit",
                "Database",
                "Compiler",
                "Browser",
            ],
            "correct_index": 0,
            "explanation": (
                "A Pod is a deployable unit."
            ),
        },
    )


def test_local_generation():

    db = MagicMock()

    result = asyncio.run(
        generate_dynamic_assessment(
            db,
            uuid4(),
            QuestionRequest(
                skills=["Python"],
                count=3,
            ),
            settings(),
        )
    )

    assert len(result) == 3
    assert all(q.skill == "Python" for q in result)

    db.add_all.assert_not_called()


def test_unknown_local_skill():

    with pytest.raises(AssessmentUnavailableError):

        asyncio.run(
            generate_dynamic_assessment(
                MagicMock(),
                uuid4(),
                QuestionRequest(
                    skills=["UnknownSkill123"],
                    count=5,
                ),
                settings(),
            )
        )


def test_ai_generation():

    owner = uuid4()
    record = generated_record(owner)

    question = GeneratedAssessmentQuestion(
        skill=record.skill,
        difficulty=record.difficulty,
        prompt=record.prompt,
        **record.payload,
    )

    db = MagicMock()

    with patch(
        "app.services.dynamic_assessment.QuestionGenerationService"
    ) as generator, patch(
        "app.services.dynamic_assessment.save_generated_questions"
    ) as save:

        generator.return_value.generate = AsyncMock(
            return_value=[question]
        )

        save.return_value = [record]

        result = asyncio.run(
            generate_dynamic_assessment(
                db,
                owner,
                QuestionRequest(
                    skills=["Kubernetes"],
                    count=1,
                ),
                settings("groq"),
            )
        )

        assert len(result) == 1
        assert result[0].id == str(record.id)

        assert "correct_index" not in (
            result[0].model_dump()
        )

        save.assert_called_once()


def test_ai_failure_local_fallback():

    with patch(
        "app.services.dynamic_assessment.QuestionGenerationService"
    ) as generator:

        generator.return_value.generate = AsyncMock(
            side_effect=QuestionGenerationError(
                "Provider unavailable"
            )
        )

        result = asyncio.run(
            generate_dynamic_assessment(
                MagicMock(),
                uuid4(),
                QuestionRequest(
                    skills=["Python"],
                    count=2,
                ),
                settings("groq"),
            )
        )

        assert len(result) == 2


def test_generated_question_evaluation():

    owner = uuid4()
    record = generated_record(owner)

    with patch(
        "app.services.dynamic_assessment.get_generated_question",
        return_value=record,
    ) as lookup:

        result = evaluate_dynamic_assessment(
            MagicMock(),
            owner,
            AssessmentSubmission(
                answers={str(record.id): 0}
            ),
        )

        assert result.score_percent == 100
        assert result.correct_answers == 1

        assert lookup.call_args.kwargs["user_id"] == owner
        assert (
            lookup.call_args.kwargs["question_type"]
            == "assessment"
        )


def test_unknown_generated_question():

    with patch(
        "app.services.dynamic_assessment.get_generated_question",
        return_value=None,
    ):

        with pytest.raises(ValueError):

            evaluate_dynamic_assessment(
                MagicMock(),
                uuid4(),
                AssessmentSubmission(
                    answers={str(uuid4()): 0}
                ),
            )


def test_generated_wrong_answer():

    owner = uuid4()
    record = generated_record(owner)

    with patch(
        "app.services.dynamic_assessment.get_generated_question",
        return_value=record,
    ):

        result = evaluate_dynamic_assessment(
            MagicMock(),
            owner,
            AssessmentSubmission(
                answers={str(record.id): 2}
            ),
        )

        assert result.score_percent == 0

        assert "Kubernetes" in (
            result.recommended_skills
        )


def test_static_evaluation_compatibility():

    result = evaluate_dynamic_assessment(
        MagicMock(),
        uuid4(),
        AssessmentSubmission(
            answers={"py-01": 2}
        ),
    )

    assert result.score_percent == 100
