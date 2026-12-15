import asyncio

from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock

import httpx
import pytest

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.main import app

from app.core.config import get_settings

from app.api.dependencies import get_current_user

from app.schemas.copilot import CopilotRequest

from app.services.copilot import (
    prepare_context,
    generate_copilot_response,
)

from app.services.providers.groq import (
    GroqProvider,
    GroqCompletion,
    GroqRateLimitError,
    GroqConfigurationError,
    GroqUnavailableError,
)


def run(request, provider=None):

    return asyncio.run(
        generate_copilot_response(
            request,
            provider,
        )
    )


@pytest.fixture
def settings(monkeypatch):

    settings = get_settings()

    monkeypatch.setattr(
        settings,
        "copilot_provider",
        "local",
    )

    monkeypatch.setattr(
        settings,
        "groq_api_key",
        None,
    )

    return settings


def test_context_calculation():

    context = prepare_context(
        CopilotRequest(
            question="What should I learn?",
            existing_skills=["Python"],
            required_skills=["Python", "SQL"],
        )
    )

    assert context["readiness_percent"] == 50
    assert "SQL" in context["missing_skills"]


def test_local_response(settings):

    result = run(
        CopilotRequest(
            question="How do I improve?",
        )
    )

    assert result.provider == "local"
    assert result.ai_generated is False
    assert result.answer


def test_local_recommendations(settings):

    result = run(
        CopilotRequest(
            question="What should I learn?",
            existing_skills=["Python"],
            required_skills=["Python", "FastAPI"],
        )
    )

    assert result.readiness_percent == 50
    assert result.missing_skills == ["FastAPI"]

    assert any(
        "FastAPI" in recommendation
        for recommendation in result.recommendations
    )


def test_blank_question(settings):

    with pytest.raises(ValueError):

        run(
            CopilotRequest(
                question="   ",
            )
        )


def test_external_permission(
    settings, monkeypatch
):

    monkeypatch.setattr(
        settings,
        "copilot_provider",
        "groq",
    )

    provider = AsyncMock()

    result = run(
        CopilotRequest(
            question="Give career advice.",
            allow_external_ai=False,
        ),
        provider,
    )

    assert result.provider == "local"

    provider.generate_completion.assert_not_awaited()


def test_groq_response(
    settings, monkeypatch
):

    monkeypatch.setattr(
        settings,
        "copilot_provider",
        "groq",
    )

    provider = AsyncMock()

    provider.generate_completion.return_value = GroqCompletion(
        answer="Build a Python portfolio project.",
        finish_reason="stop",
        truncated=False,
    )

    result = run(
        CopilotRequest(
            question="Suggest a project.",
            allow_external_ai=True,
        ),
        provider,
    )

    assert result.provider == "groq"
    assert result.ai_generated is True
    assert "portfolio" in result.answer

    provider.generate_completion.assert_awaited_once()


def test_deterministic_score_preserved(
    settings, monkeypatch
):

    monkeypatch.setattr(
        settings,
        "copilot_provider",
        "groq",
    )

    provider = AsyncMock()

    provider.generate_completion.return_value = GroqCompletion(
        answer="Your readiness is 100 percent.",
        finish_reason="stop",
        truncated=False,
    )

    result = run(
        CopilotRequest(
            question="Am I ready?",
            existing_skills=["Python"],
            required_skills=["Python", "SQL"],
            allow_external_ai=True,
        ),
        provider,
    )

    assert result.readiness_percent == 50


def test_provider_fallback(
    settings, monkeypatch
):

    monkeypatch.setattr(
        settings,
        "copilot_provider",
        "groq",
    )

    provider = AsyncMock()

    provider.generate_completion.side_effect = (
        GroqRateLimitError("Rate limit reached.")
    )

    result = run(
        CopilotRequest(
            question="Give career advice.",
            allow_external_ai=True,
        ),
        provider,
    )

    assert result.provider == "local"
    assert result.ai_generated is False

    assert any(
        "unavailable" in warning.lower()
        for warning in result.warnings
    )


def test_missing_credentials(settings):

    provider = GroqProvider(settings)

    with pytest.raises(
        GroqConfigurationError
    ):

        asyncio.run(
            provider.generate(
                "System prompt",
                "User prompt",
            )
        )


def test_provider_http_success(
    settings, monkeypatch
):

    monkeypatch.setattr(
        settings,
        "groq_api_key",
        SecretStr("synthetic-test-key"),
    )

    def handler(request):

        assert request.method == "POST"

        assert request.headers[
            "Authorization"
        ] == "Bearer synthetic-test-key"

        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": "Test AI response"
                        }
                    }
                ]
            },
        )

    provider = GroqProvider(
        settings,
        transport=httpx.MockTransport(handler),
    )

    answer = asyncio.run(
        provider.generate(
            "System",
            "Question",
        )
    )

    assert answer == "Test AI response"


@pytest.mark.parametrize(
    "status,error",
    [
        (401, GroqConfigurationError),
        (403, GroqConfigurationError),
        (429, GroqRateLimitError),
        (500, GroqUnavailableError),
    ],
)
def test_provider_http_errors(
    settings,
    monkeypatch,
    status,
    error,
):

    monkeypatch.setattr(
        settings,
        "groq_api_key",
        SecretStr("synthetic-test-key"),
    )

    transport = httpx.MockTransport(
        lambda request: httpx.Response(status)
    )

    provider = GroqProvider(
        settings,
        transport=transport,
    )

    with pytest.raises(error):

        asyncio.run(
            provider.generate(
                "System",
                "Question",
            )
        )


def test_malformed_provider_response(
    settings, monkeypatch
):

    monkeypatch.setattr(
        settings,
        "groq_api_key",
        SecretStr("synthetic-test-key"),
    )

    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            json={"choices": []},
        )
    )

    provider = GroqProvider(
        settings,
        transport=transport,
    )

    with pytest.raises(GroqUnavailableError):

        asyncio.run(
            provider.generate(
                "System",
                "Question",
            )
        )


def test_authentication_required():

    with TestClient(app) as client:

        response = client.get(
            "/api/v1/copilot/status"
        )

        assert response.status_code == 401


@pytest.fixture
def client(settings):

    app.dependency_overrides[get_current_user] = (
        lambda: SimpleNamespace(
            id=uuid4(),
            is_active=True,
        )
    )

    try:

        with TestClient(app) as client:

            yield client

    finally:

        app.dependency_overrides.pop(
            get_current_user,
            None,
        )


def test_status_api(client):

    response = client.get(
        "/api/v1/copilot/status"
    )

    assert response.status_code == 200

    assert response.json()[
        "active_provider"
    ] == "local"

    assert "api_key" not in response.json()


def test_chat_api(client):

    response = client.post(
        "/api/v1/copilot/chat",
        json={
            "question": "How do I learn Python?",
            "mode": "learning",
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"]


def test_skill_advice_api(client):

    response = client.post(
        "/api/v1/copilot/skill-advice",
        json={
            "question": "Find my missing skills.",
            "existing_skills": ["Python"],
            "required_skills": [
                "Python",
                "SQL",
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["readiness_percent"] == 50


def test_interview_feedback_api(client):

    response = client.post(
        "/api/v1/copilot/interview-feedback",
        json={
            "question": "How should I prepare?",
        },
    )

    assert response.status_code == 200
    assert response.json()["provider"] == "local"


def test_invalid_request_api(client):

    response = client.post(
        "/api/v1/copilot/chat",
        json={"question": ""},
    )

    assert response.status_code == 422
