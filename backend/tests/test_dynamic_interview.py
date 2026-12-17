"""Tests for AI-powered interview practice."""

import asyncio
import json

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from pydantic import SecretStr, ValidationError

from app.schemas.assessment import (
    QuestionRequest,
    InterviewSubmission,
)

from app.schemas.generated_question import (
    GeneratedInterviewQuestion,
)

from app.schemas.interview_ai import (
    SemanticInterviewEvaluation,
)

from app.services.dynamic_interview import (
    generate_dynamic_interview,
    evaluate_dynamic_interview,
    InterviewUnavailableError,
)

from app.services.interview_evaluation import (
    evaluate_semantically,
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


def semantic_data():

    return {
        "correctness": 90,
        "completeness": 80,
        "relevance": 100,
        "clarity": 90,
        "strengths": [
            "Accurate explanation."
        ],
        "improvements": [
            "Include a practical example."
        ],
        "summary": "Good conceptual understanding.",
    }


def semantic_result():

    return SemanticInterviewEvaluation(
        **semantic_data()
    )


def generated_record(owner):

    return SimpleNamespace(
        id=uuid4(),
        user_id=owner,
        question_type="interview",
        skill="Kubernetes",
        difficulty="beginner",
        prompt="Explain the purpose of Kubernetes Pods.",
        payload={
            "reference": (
                "Pods are deployable units that "
                "contain one or more containers."
            ),
            "concepts": [
                "containers",
                "deployable",
            ],
        },
    )


def test_weighted_score():

    assert semantic_result().overall_score == 89.0


def test_invalid_semantic_score():

    data = semantic_data()
    data["correctness"] = 101

    with pytest.raises(ValidationError):

        SemanticInterviewEvaluation(
            **data
        )


def test_invalid_semantic_type():

    data = semantic_data()
    data["clarity"] = "90"

    with pytest.raises(ValidationError):

        SemanticInterviewEvaluation(
            **data
        )


def test_local_interview_generation():

    result = asyncio.run(
        generate_dynamic_interview(
            MagicMock(),
            uuid4(),
            QuestionRequest(
                skills=["Python"],
                count=3,
            ),
            settings(),
        )
    )

    assert len(result) == 3


def test_unknown_local_skill():

    with pytest.raises(
        InterviewUnavailableError
    ):

        asyncio.run(
            generate_dynamic_interview(
                MagicMock(),
                uuid4(),
                QuestionRequest(
                    skills=["UnknownSkill123"],
                    count=3,
                ),
                settings(),
            )
        )


def test_ai_interview_generation():

    owner = uuid4()
    record = generated_record(owner)

    question = GeneratedInterviewQuestion(
        skill=record.skill,
        difficulty=record.difficulty,
        prompt=record.prompt,
        **record.payload,
    )

    with patch(
        "app.services.dynamic_interview.QuestionGenerationService"
    ) as generator, patch(
        "app.services.dynamic_interview.save_generated_questions"
    ) as save:

        generator.return_value.generate = AsyncMock(
            return_value=[question]
        )

        save.return_value = [record]

        result = asyncio.run(
            generate_dynamic_interview(
                MagicMock(),
                owner,
                QuestionRequest(
                    skills=["Kubernetes"],
                    count=1,
                ),
                settings("groq"),
            )
        )

        assert len(result) == 1

        data = result[0].model_dump()

        assert data["id"] == str(record.id)
        assert "reference" not in data
        assert "concepts" not in data

        save.assert_called_once()


def test_ai_generation_fallback():

    with patch(
        "app.services.dynamic_interview.QuestionGenerationService"
    ) as generator:

        generator.return_value.generate = AsyncMock(
            side_effect=QuestionGenerationError(
                "Unavailable"
            )
        )

        result = asyncio.run(
            generate_dynamic_interview(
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


def test_static_keyword_evaluation():

    result = asyncio.run(
        evaluate_dynamic_interview(
            MagicMock(),
            uuid4(),
            InterviewSubmission(
                question_id="int-py-01",
                answer=(
                    "Lists are mutable sequences. "
                    "Tuples are immutable."
                ),
            ),
            settings(),
        )
    )

    assert result.evaluation_mode == "keyword"
    assert result.overall_score is None


def test_generated_keyword_evaluation():

    owner = uuid4()
    record = generated_record(owner)

    with patch(
        "app.services.dynamic_interview.get_generated_question",
        return_value=record,
    ) as lookup:

        result = asyncio.run(
            evaluate_dynamic_interview(
                MagicMock(),
                owner,
                InterviewSubmission(
                    question_id=str(record.id),
                    answer=(
                        "Pods are deployable units "
                        "that contain containers."
                    ),
                ),
                settings(),
            )
        )

        assert result.concept_coverage_percent == 100

        assert (
            lookup.call_args.kwargs["user_id"]
            == owner
        )


def test_unknown_generated_question():

    with patch(
        "app.services.dynamic_interview.get_generated_question",
        return_value=None,
    ):

        with pytest.raises(ValueError):

            asyncio.run(
                evaluate_dynamic_interview(
                    MagicMock(),
                    uuid4(),
                    InterviewSubmission(
                        question_id=str(uuid4()),
                        answer="Example answer",
                    ),
                    settings(),
                )
            )


def test_semantic_evaluation_success():

    with patch(
        "app.services.dynamic_interview.evaluate_semantically",
        new_callable=AsyncMock,
    ) as evaluator:

        evaluator.return_value = semantic_result()

        result = asyncio.run(
            evaluate_dynamic_interview(
                MagicMock(),
                uuid4(),
                InterviewSubmission(
                    question_id="int-py-01",
                    answer="Lists and tuples are sequences.",
                ),
                settings("groq"),
            )
        )

        assert result.evaluation_mode == "semantic"
        assert result.overall_score == 89.0

        assert result.semantic_evaluation is not None


def test_semantic_fallback():

    with patch(
        "app.services.dynamic_interview.evaluate_semantically",
        new_callable=AsyncMock,
    ) as evaluator:

        evaluator.return_value = None

        result = asyncio.run(
            evaluate_dynamic_interview(
                MagicMock(),
                uuid4(),
                InterviewSubmission(
                    question_id="int-py-01",
                    answer="Lists are mutable.",
                ),
                settings("groq"),
            )
        )

        assert result.evaluation_mode == "keyword"
        assert result.overall_score is None

        assert any(
            "AI evaluation unavailable" in warning
            for warning in result.warnings
        )


def test_semantic_provider_valid_response():

    provider = SimpleNamespace(
        generate_completion=AsyncMock(
            return_value=SimpleNamespace(
                answer=json.dumps(semantic_data()),
                truncated=False,
            )
        )
    )

    question = {
        "skill": "Python",
        "prompt": "Explain Python lists.",
        "reference": "Lists are mutable sequences.",
        "concepts": ["mutable", "sequence"],
    }

    result = asyncio.run(
        evaluate_semantically(
            settings("groq"),
            question,
            "Lists are mutable sequences.",
            provider=provider,
        )
    )

    assert result is not None
    assert result.overall_score == 89.0


def test_semantic_provider_invalid_json():

    provider = SimpleNamespace(
        generate_completion=AsyncMock(
            return_value=SimpleNamespace(
                answer="Invalid response",
                truncated=False,
            )
        )
    )

    question = {
        "skill": "Python",
        "prompt": "Explain Python lists.",
        "reference": "Lists are mutable sequences.",
        "concepts": ["mutable", "sequence"],
    }

    result = asyncio.run(
        evaluate_semantically(
            settings("groq"),
            question,
            "Lists are mutable.",
            provider=provider,
        )
    )

    assert result is None


def test_semantic_provider_truncation():

    provider = SimpleNamespace(
        generate_completion=AsyncMock(
            return_value=SimpleNamespace(
                answer=json.dumps(semantic_data()),
                truncated=True,
            )
        )
    )

    question = {
        "skill": "Python",
        "prompt": "Explain Python lists.",
        "reference": "Lists are mutable sequences.",
        "concepts": ["mutable", "sequence"],
    }

    result = asyncio.run(
        evaluate_semantically(
            settings("groq"),
            question,
            "Example answer.",
            provider=provider,
        )
    )

    assert result is None
