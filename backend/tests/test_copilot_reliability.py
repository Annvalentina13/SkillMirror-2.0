import asyncio

import httpx
import pytest
from pydantic import SecretStr

from app.core.config import get_settings
from app.schemas.copilot import CopilotRequest
from app.services.copilot import generate_copilot_response, prepare_context
from app.services.providers.groq import GroqProvider, MAX_ANSWER_CHARACTERS


@pytest.fixture
def settings(monkeypatch):
    config = get_settings()
    monkeypatch.setattr(config, 'copilot_provider', 'groq')
    monkeypatch.setattr(config, 'groq_api_key', SecretStr('synthetic-test-key'))
    return config


@pytest.fixture
def candidate():
    return CopilotRequest(
        question='Create a backend development learning plan.',
        target_career='Python Backend Developer',
        existing_skills=['Python', 'SQL', 'Git'],
        required_skills=['Python', 'SQL', 'Git', 'FastAPI', 'Docker', 'PostgreSQL'],
        mode='learning',
        allow_external_ai=True,
    )


def run(request, provider):
    return asyncio.run(generate_copilot_response(request, provider))


def make_provider(settings, handler):
    return GroqProvider(settings, transport=httpx.MockTransport(handler))


def assert_fallback(result, candidate):
    context = prepare_context(candidate)
    assert result.provider == 'local'
    assert result.ai_generated is False
    assert result.model is None
    assert result.answer.strip()
    assert result.matched_skills == context['matched_skills']
    assert result.missing_skills == context['missing_skills']
    assert result.readiness_percent == context['readiness_percent'] == 50.0
    assert result.recommendations
    assert result.truncated is False
    assert result.finish_reason is None
    assert any('unavailable' in warning.lower() for warning in result.warnings)


@pytest.mark.parametrize('status_code', [401, 403, 429, 500, 503])
def test_http_failure_recovery(settings, candidate, status_code):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(status_code)

    result = run(candidate, make_provider(settings, handler))
    assert len(calls) == 1
    assert_fallback(result, candidate)


@pytest.mark.parametrize('error_type', [httpx.ConnectError, httpx.ConnectTimeout, httpx.ReadTimeout])
def test_network_failure_recovery(settings, candidate, error_type):
    def handler(request):
        raise error_type('Simulated network failure', request=request)

    assert_fallback(run(candidate, make_provider(settings, handler)), candidate)


@pytest.mark.parametrize('payload', [
    {},
    {'choices': []},
    {'choices': [{'message': {}}]},
    {'choices': [{'message': {'content': None}}]},
    {'choices': [{'message': {'content': 123}}]},
    {'choices': [{'message': {'content': ''}}]},
    {'choices': [{'message': {'content': '   '}}]},
])
def test_invalid_response_recovery(settings, candidate, payload):
    provider = make_provider(settings, lambda request: httpx.Response(200, json=payload))
    assert_fallback(run(candidate, provider), candidate)


def test_invalid_json_recovery(settings, candidate):
    provider = make_provider(settings, lambda request: httpx.Response(200, content=b'Invalid JSON'))
    assert_fallback(run(candidate, provider), candidate)


def forbidden_request(request):
    pytest.fail('Unexpected external network request')


def test_consent_denied_no_network(settings, candidate):
    request = candidate.model_copy(update={'allow_external_ai': False})
    result = run(request, make_provider(settings, forbidden_request))
    assert result.provider == 'local'
    assert result.ai_generated is False
    assert result.readiness_percent == 50.0
    assert result.truncated is False
    assert any('not authorized' in warning.lower() for warning in result.warnings)


def test_local_mode_no_network(settings, candidate, monkeypatch):
    monkeypatch.setattr(settings, 'copilot_provider', 'local')
    result = run(candidate, make_provider(settings, forbidden_request))
    assert result.provider == 'local'
    assert result.ai_generated is False
    assert result.readiness_percent == 50.0


def test_missing_credentials_fallback(settings, candidate, monkeypatch):
    monkeypatch.setattr(settings, 'groq_api_key', None)
    assert_fallback(run(candidate, make_provider(settings, forbidden_request)), candidate)


def completion_response(answer, reason):
    return httpx.Response(200, json={'choices': [{'message': {'content': answer}, 'finish_reason': reason}]})


def test_successful_hybrid_integrity(settings, candidate):
    calls = []

    def handler(request):
        calls.append(request)
        return completion_response('Learn FastAPI, Docker and PostgreSQL.', 'stop')

    provider = make_provider(settings, handler)
    ai = run(candidate, provider)
    local = run(candidate.model_copy(update={'allow_external_ai': False}), provider)
    assert len(calls) == 1
    assert ai.provider == 'groq'
    assert ai.ai_generated is True
    assert ai.model == settings.groq_model
    assert ai.finish_reason == 'stop'
    assert ai.truncated is False
    assert local.provider == 'local'
    assert local.ai_generated is False
    assert ai.readiness_percent == local.readiness_percent == 50.0
    assert ai.matched_skills == local.matched_skills
    assert ai.missing_skills == local.missing_skills
    assert ai.recommendations == local.recommendations


@pytest.mark.parametrize('answer,reason', [
    ('Partial career guidance', 'length'),
    ('A' * (MAX_ANSWER_CHARACTERS + 1), 'stop'),
])
def test_truncation_warning_and_metrics(settings, candidate, answer, reason):
    provider = make_provider(settings, lambda request: completion_response(answer, reason))
    result = run(candidate, provider)
    assert result.provider == 'groq'
    assert result.ai_generated is True
    assert result.answer == answer[:MAX_ANSWER_CHARACTERS]
    assert result.finish_reason == reason
    assert result.truncated is True
    assert result.readiness_percent == 50.0
    assert any('incomplete' in warning.lower() for warning in result.warnings)
