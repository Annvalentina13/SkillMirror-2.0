from types import SimpleNamespace
from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_current_user

from app.schemas.assessment import (
    QuestionRequest,
    InterviewSubmission,
)

from app.services.interview import (
    generate_interview,
    evaluate_interview,
    contains_concept,
)


def test_generate_interview():

    questions = generate_interview(
        QuestionRequest(count=3)
    )

    assert len(questions) == 3


def test_interview_skill_filter():

    questions = generate_interview(
        QuestionRequest(skills=["Python"])
    )

    assert len(questions) == 10


def test_reference_answer_hidden():

    result = generate_interview(
        QuestionRequest(count=1)
    )

    assert "reference" not in result[0].model_dump()
    assert "concepts" not in result[0].model_dump()


def test_full_concept_coverage():

    result = evaluate_interview(
        InterviewSubmission(
            question_id="int-py-01",
            answer=(
                "A list is a mutable sequence. "
                "A tuple is immutable."
            ),
        )
    )

    assert result.concept_coverage_percent == 100
    assert not result.missing_concepts


def test_partial_coverage():

    result = evaluate_interview(
        InterviewSubmission(
            question_id="int-py-01",
            answer="Lists are mutable.",
        )
    )

    assert result.concept_coverage_percent == 33.33
    assert "immutable" in result.missing_concepts


def test_word_boundary():

    assert contains_concept(
        "A tuple is immutable.",
        "immutable",
    )

    assert not contains_concept(
        "A tuple is immutable.",
        "mutable",
    )


def test_invalid_interview_question():

    with pytest.raises(ValueError):

        evaluate_interview(
            InterviewSubmission(
                question_id="invalid",
                answer="Example answer",
            )
        )


def test_blank_answer():

    with pytest.raises(ValueError):

        evaluate_interview(
            InterviewSubmission(
                question_id="int-py-01",
                answer="   ",
            )
        )


def test_interview_requires_authentication():

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/interviews/generate",
            json={"count": 3},
        )

        assert response.status_code == 401


def test_interview_api():

    from unittest.mock import MagicMock, patch
    from app.db.session import get_db

    previous = dict(app.dependency_overrides)

    owner = uuid4()

    app.dependency_overrides[get_current_user] = (
        lambda: SimpleNamespace(
            id=owner,
            is_active=True,
        )
    )

    app.dependency_overrides[get_db] = (
        lambda: MagicMock()
    )

    try:

        with patch(
            "app.services.dynamic_interview.get_settings",
            return_value=SimpleNamespace(
                copilot_provider="local",
                groq_api_key=None,
            ),
        ):

            with TestClient(app) as client:

                response = client.post(
                    "/api/v1/interviews/generate",
                    json={
                        "skills": ["Python"],
                        "count": 2,
                    },
                )

                assert response.status_code == 200
                assert len(response.json()) == 2

                response = client.post(
                    "/api/v1/interviews/evaluate",
                    json={
                        "question_id": "int-py-01",
                        "answer": (
                            "Lists are mutable sequences. "
                            "Tuples are immutable."
                        ),
                    },
                )

                assert response.status_code == 200
                assert "reference_answer" in response.json()

                assert (
                    response.json()["evaluation_mode"]
                    == "keyword"
                )

    finally:

        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)

