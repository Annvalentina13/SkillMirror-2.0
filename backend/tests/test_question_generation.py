"""Tests for AI question generation and validation."""

import asyncio
import json

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from pydantic import ValidationError

from app.schemas.assessment import QuestionRequest

from app.schemas.generated_question import (
    GeneratedAssessmentQuestion,
    GeneratedInterviewQuestion,
)

from app.services.question_generation import (
    QuestionGenerationService,
    QuestionGenerationError,
    parse_json_response,
    prepare_skills,
)


def assessment_question(number=1):

    return {
        "skill": "Kubernetes",
        "difficulty": "intermediate",
        "prompt": (
            f"Which Kubernetes concept is tested "
            f"in question {number}?"
        ),
        "options": [
            "Pod",
            "Service",
            "Deployment",
            "ConfigMap",
        ],
        "correct_index": 0,
        "explanation": (
            "Example explanation for validation testing."
        ),
    }


def interview_question():

    return {
        "skill": "Kubernetes",
        "difficulty": "intermediate",
        "prompt": "Explain the purpose of Kubernetes Pods.",
        "reference": (
            "A Pod is the smallest deployable "
            "computing unit in Kubernetes."
        ),
        "concepts": [
            "container",
            "deployment",
        ],
    }


def completion(questions, truncated=False):

    return SimpleNamespace(
        answer=json.dumps(
            {"questions": questions}
        ),
        truncated=truncated,
        finish_reason=(
            "length" if truncated else "stop"
        ),
    )


def make_service(responses):

    provider = SimpleNamespace(
        generate_completion=AsyncMock(
            side_effect=responses
        )
    )

    service = QuestionGenerationService(
        settings=SimpleNamespace(),
        provider=provider,
    )

    return service, provider


def request(count=1):

    return QuestionRequest(
        skills=["Kubernetes"],
        difficulty="intermediate",
        count=count,
    )


def test_valid_assessment():

    result = GeneratedAssessmentQuestion.model_validate(
        assessment_question()
    )

    assert result.correct_index == 0


def test_invalid_answer_index():

    question = assessment_question()
    question["correct_index"] = 4

    with pytest.raises(ValidationError):

        GeneratedAssessmentQuestion.model_validate(
            question
        )


def test_duplicate_options():

    question = assessment_question()

    question["options"] = [
        "Pod",
        "pod",
        "Service",
        "Deployment",
    ]

    with pytest.raises(ValidationError):

        GeneratedAssessmentQuestion.model_validate(
            question
        )


def test_invalid_option_count():

    question = assessment_question()

    question["options"] = [
        "Pod",
        "Service",
    ]

    with pytest.raises(ValidationError):

        GeneratedAssessmentQuestion.model_validate(
            question
        )


def test_valid_interview():

    result = GeneratedInterviewQuestion.model_validate(
        interview_question()
    )

    assert len(result.concepts) == 2


def test_duplicate_concepts():

    question = interview_question()
    question["concepts"] = ["Pod", "pod"]

    with pytest.raises(ValidationError):

        GeneratedInterviewQuestion.model_validate(
            question
        )


def test_invalid_difficulty():

    question = assessment_question()
    question["difficulty"] = "expert"

    with pytest.raises(ValidationError):

        GeneratedAssessmentQuestion.model_validate(
            question
        )


def test_unexpected_fields():

    question = assessment_question()
    question["unexpected"] = True

    with pytest.raises(ValidationError):

        GeneratedAssessmentQuestion.model_validate(
            question
        )


def test_skill_normalization():

    assert prepare_skills(
        [" Kubernetes ", "kubernetes", "", "Python"]
    ) == ["Kubernetes", "Python"]


def test_invalid_json():

    with pytest.raises(QuestionGenerationError):

        parse_json_response("invalid JSON")


def test_markdown_json():

    result = parse_json_response(
        '```json\n{"questions": []}\n```'
    )

    assert result == {"questions": []}


def test_assessment_generation():

    service, provider = make_service([
        completion([assessment_question()])
    ])

    result = asyncio.run(
        service.generate(
            request(),
            "assessment",
        )
    )

    assert len(result) == 1
    assert result[0].skill == "Kubernetes"

    assert (
        provider.generate_completion.await_count == 1
    )


def test_interview_generation():

    service, _ = make_service([
        completion([interview_question()])
    ])

    result = asyncio.run(
        service.generate(
            request(),
            "interview",
        )
    )

    assert len(result) == 1
    assert result[0].reference


def test_batch_generation():

    service, provider = make_service([
        completion([
            assessment_question(i)
            for i in range(5)
        ]),
        completion([
            assessment_question(i)
            for i in range(5, 7)
        ]),
    ])

    result = asyncio.run(
        service.generate(
            request(count=7),
            "assessment",
        )
    )

    assert len(result) == 7

    assert (
        provider.generate_completion.await_count == 2
    )


def test_truncated_response_retry():

    service, provider = make_service([
        completion(
            [assessment_question()],
            truncated=True,
        ),
        completion([assessment_question()]),
    ])

    result = asyncio.run(
        service.generate(
            request(),
            "assessment",
        )
    )

    assert len(result) == 1

    assert (
        provider.generate_completion.await_count == 2
    )


def test_duplicate_questions_rejected():

    duplicate = assessment_question()

    service, _ = make_service([
        completion([duplicate, duplicate]),
        completion([duplicate, duplicate]),
    ])

    with pytest.raises(QuestionGenerationError):

        asyncio.run(
            service.generate(
                request(count=2),
                "assessment",
            )
        )


def test_wrong_skill_rejected():

    question = assessment_question()
    question["skill"] = "Python"

    service, _ = make_service([
        completion([question]),
        completion([question]),
    ])

    with pytest.raises(QuestionGenerationError):

        asyncio.run(
            service.generate(
                request(),
                "assessment",
            )
        )


def test_wrong_difficulty_rejected():

    question = assessment_question()
    question["difficulty"] = "beginner"

    service, _ = make_service([
        completion([question]),
        completion([question]),
    ])

    with pytest.raises(QuestionGenerationError):

        asyncio.run(
            service.generate(
                request(),
                "assessment",
            )
        )


def test_wrong_question_count():

    service, _ = make_service([
        completion([assessment_question()]),
        completion([assessment_question()]),
    ])

    with pytest.raises(QuestionGenerationError):

        asyncio.run(
            service.generate(
                request(count=2),
                "assessment",
            )
        )
