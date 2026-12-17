"""Tests for generated-question persistence and privacy."""

from uuid import uuid4
from unittest.mock import MagicMock

import pytest

from app.db.generated_question import GeneratedQuestion

from app.schemas.generated_question import (
    GeneratedAssessmentQuestion,
    GeneratedInterviewQuestion,
)

from app.services.generated_questions import (
    save_generated_questions,
    get_generated_question,
    to_public_question,
    to_evaluation_question,
)


def assessment():

    return GeneratedAssessmentQuestion(
        skill="Kubernetes",
        difficulty="intermediate",
        prompt="What is the smallest deployable unit?",
        options=[
            "Pod",
            "Service",
            "Node",
            "Cluster",
        ],
        correct_index=0,
        explanation=(
            "A Pod is the smallest deployable unit."
        ),
    )


def interview():

    return GeneratedInterviewQuestion(
        skill="Kubernetes",
        difficulty="intermediate",
        prompt="Explain the purpose of Kubernetes Pods.",
        reference=(
            "Pods contain one or more containers."
        ),
        concepts=["pods", "containers"],
    )


def record(question_type="assessment"):

    question = (
        assessment()
        if question_type == "assessment"
        else interview()
    )

    return GeneratedQuestion(
        id=uuid4(),
        user_id=uuid4(),
        question_type=question_type,
        skill=question.skill,
        difficulty=question.difficulty,
        prompt=question.prompt,
        payload=question.model_dump(
            exclude={
                "skill",
                "difficulty",
                "prompt",
            }
        ),
        provider="groq",
        model="test-model",
    )


def test_save_assessment():

    db = MagicMock()
    owner = uuid4()

    records = save_generated_questions(
        db,
        owner,
        [assessment()],
        "assessment",
        "test-model",
    )

    assert len(records) == 1
    assert records[0].user_id == owner
    assert records[0].payload["correct_index"] == 0

    db.add_all.assert_called_once()
    db.flush.assert_called_once()
    db.commit.assert_called_once()


def test_save_interview():

    db = MagicMock()

    records = save_generated_questions(
        db,
        uuid4(),
        [interview()],
        "interview",
        "test-model",
    )

    assert records[0].question_type == "interview"
    assert "reference" in records[0].payload


def test_wrong_question_type():

    db = MagicMock()

    with pytest.raises(ValueError):

        save_generated_questions(
            db,
            uuid4(),
            [interview()],
            "assessment",
            "test-model",
        )

    db.commit.assert_not_called()


def test_database_rollback():

    db = MagicMock()
    db.commit.side_effect = RuntimeError(
        "Database failure"
    )

    with pytest.raises(RuntimeError):

        save_generated_questions(
            db,
            uuid4(),
            [assessment()],
            "assessment",
            "test-model",
        )

    db.rollback.assert_called_once()


def test_invalid_uuid():

    db = MagicMock()

    result = get_generated_question(
        db,
        uuid4(),
        "invalid-id",
        "assessment",
    )

    assert result is None

    db.execute.assert_not_called()


def test_owner_filter():

    db = MagicMock()

    question = record()

    db.execute.return_value.scalar_one_or_none.return_value = (
        question
    )

    result = get_generated_question(
        db,
        question.user_id,
        str(question.id),
        "assessment",
    )

    assert result == question

    statement = db.execute.call_args.args[0]

    parameters = list(
        statement.compile().params.values()
    )

    assert question.id in parameters
    assert question.user_id in parameters
    assert "assessment" in parameters


def test_unknown_question():

    db = MagicMock()

    db.execute.return_value.scalar_one_or_none.return_value = (
        None
    )

    result = get_generated_question(
        db,
        uuid4(),
        str(uuid4()),
        "assessment",
    )

    assert result is None


def test_public_assessment_privacy():

    result = to_public_question(
        record()
    ).model_dump()

    assert "options" in result
    assert "correct_index" not in result
    assert "explanation" not in result
    assert "payload" not in result
    assert "user_id" not in result


def test_public_interview_privacy():

    result = to_public_question(
        record("interview")
    ).model_dump()

    assert "reference" not in result
    assert "concepts" not in result
    assert "payload" not in result


def test_assessment_evaluation_data():

    result = to_evaluation_question(
        record()
    )

    assert result["correct_index"] == 0
    assert result["explanation"]
    assert len(result["options"]) == 4


def test_interview_evaluation_data():

    result = to_evaluation_question(
        record("interview")
    )

    assert result["reference"]
    assert result["concepts"] == [
        "pods",
        "containers",
    ]
