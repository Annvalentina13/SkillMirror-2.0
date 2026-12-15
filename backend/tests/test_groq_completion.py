
import asyncio

import httpx
import pytest

from pydantic import SecretStr

from app.core.config import get_settings

from app.services.providers.groq import (
    GroqProvider,
    GroqCompletion,
    MAX_ANSWER_CHARACTERS,
)


@pytest.fixture
def settings(monkeypatch):

    config = get_settings()

    monkeypatch.setattr(
        config,
        "groq_api_key",
        SecretStr("synthetic-completion-test-key"),
    )

    return config


def make_provider(
    settings,
    answer,
    finish_reason,
):

    def handler(request):

        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": answer,
                        },
                        "finish_reason": finish_reason,
                    }
                ]
            },
        )

    return GroqProvider(
        settings,
        transport=httpx.MockTransport(handler),
    )


def generate(provider):

    return asyncio.run(
        provider.generate_completion(
            "System prompt",
            "Career guidance question",
        )
    )


def test_normal_completion(settings):

    provider = make_provider(
        settings,
        "Learn Python and SQL.",
        "stop",
    )

    result = generate(provider)

    assert isinstance(result, GroqCompletion)
    assert result.answer == "Learn Python and SQL."
    assert result.finish_reason == "stop"
    assert result.truncated is False


def test_token_limit_truncation(settings):

    provider = make_provider(
        settings,
        "This answer may be incomplete.",
        "length",
    )

    result = generate(provider)

    assert result.finish_reason == "length"
    assert result.truncated is True
    assert result.answer


def test_character_limit_truncation(settings):

    provider = make_provider(
        settings,
        "A" * (MAX_ANSWER_CHARACTERS + 100),
        "stop",
    )

    result = generate(provider)

    assert len(result.answer) == MAX_ANSWER_CHARACTERS
    assert result.truncated is True


def test_exact_character_limit(settings):

    provider = make_provider(
        settings,
        "A" * MAX_ANSWER_CHARACTERS,
        "stop",
    )

    result = generate(provider)

    assert len(result.answer) == MAX_ANSWER_CHARACTERS
    assert result.truncated is False


def test_missing_finish_reason(settings):

    def handler(request):

        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": "Career guidance",
                        },
                    }
                ]
            },
        )

    provider = GroqProvider(
        settings,
        transport=httpx.MockTransport(handler),
    )

    result = generate(provider)

    assert result.answer == "Career guidance"
    assert result.finish_reason is None
    assert result.truncated is False


def test_invalid_finish_reason(settings):

    provider = make_provider(
        settings,
        "Career guidance",
        123,
    )

    result = generate(provider)

    assert result.finish_reason is None
    assert result.truncated is False


def test_legacy_generate_compatibility(settings):

    provider = make_provider(
        settings,
        "Build a portfolio project.",
        "stop",
    )

    answer = asyncio.run(
        provider.generate(
            "System",
            "Question",
        )
    )

    assert isinstance(answer, str)
    assert answer == "Build a portfolio project."
