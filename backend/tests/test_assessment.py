from types import SimpleNamespace
from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_current_user

from app.data.question_bank import QUESTION_BANK

from app.schemas.assessment import (
    QuestionRequest,
    AssessmentSubmission,
)

from app.services.assessment import (
    generate_assessment,
    evaluate_assessment,
)


def test_question_bank():

    ids = [q["id"] for q in QUESTION_BANK]

    assert len(ids) == len(set(ids))
    assert len(ids) == 25

    for q in QUESTION_BANK:
        assert 0 <= q["correct_index"] < len(q["options"])


def test_generate_questions():

    result = generate_assessment(
        QuestionRequest(count=5)
    )

    assert len(result) == 5


def test_skill_filter():

    result = generate_assessment(
        QuestionRequest(skills=["Python"])
    )

    assert len(result) == 10
    assert all(q.skill == "Python" for q in result)


def test_difficulty_filter():

    result = generate_assessment(
        QuestionRequest(
            difficulty="beginner",
            count=5,
        )
    )

    assert result
    assert all(
        q.difficulty == "beginner"
        for q in result
    )


def test_answer_not_exposed():

    questions = generate_assessment(
        QuestionRequest(count=1)
    )

    data = questions[0].model_dump()

    assert "correct_index" not in data
    assert "explanation" not in data


def test_perfect_score():

    result = evaluate_assessment(
        AssessmentSubmission(
            answers={
                "py-01": 2,
                "sql-01": 2,
            }
        )
    )

    assert result.score_percent == 100
    assert result.correct_answers == 2


def test_partial_score():

    result = evaluate_assessment(
        AssessmentSubmission(
            answers={
                "py-01": 2,
                "sql-01": 0,
            }
        )
    )

    assert result.score_percent == 50
    assert "SQL" in result.recommended_skills


def test_invalid_question():

    with pytest.raises(ValueError):

        evaluate_assessment(
            AssessmentSubmission(
                answers={"invalid": 0}
            )
        )


def test_invalid_answer_index():

    with pytest.raises(ValueError):

        evaluate_assessment(
            AssessmentSubmission(
                answers={"py-01": 99}
            )
        )


def test_assessment_requires_authentication():

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/assessments/generate",
            json={"count": 5},
        )

        assert response.status_code == 401


def test_assessment_api():

    from unittest.mock import MagicMock, patch
    from app.db.session import get_db

    previous_overrides = dict(app.dependency_overrides)

    app.dependency_overrides[get_current_user] = (
        lambda: SimpleNamespace(
            id=uuid4(),
            is_active=True,
        )
    )

    app.dependency_overrides[get_db] = (
        lambda: MagicMock()
    )

    try:

        with patch(
            "app.services.dynamic_assessment.get_settings",
            return_value=SimpleNamespace(
                copilot_provider="local",
                groq_api_key=None,
            ),
        ):

            with TestClient(app) as client:

                response = client.post(
                    "/api/v1/assessments/generate",
                    json={
                        "skills": ["Python"],
                        "count": 2,
                    },
                )

                assert response.status_code == 200
                assert len(response.json()) == 2

                response = client.post(
                    "/api/v1/assessments/evaluate",
                    json={
                        "answers": {"py-01": 2}
                    },
                )

                assert response.status_code == 200
                assert response.json()["score_percent"] == 100

    finally:

        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)

