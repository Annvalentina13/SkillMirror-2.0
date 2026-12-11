import asyncio

from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import httpx
import pytest

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.api.dependencies import get_current_user

from app.schemas.portfolio import (
    PortfolioRequest,
    RepositorySummary,
)

from app.services.portfolio import (
    analyze_repositories,
    analyze_portfolio,
)

from app.services.providers.github import (
    GitHubProvider,
    GitHubNotFoundError,
    GitHubRateLimitError,
    GitHubUnavailableError,
)


@pytest.fixture
def repositories():

    return [

        RepositorySummary(
            name="project-one",
            url="https://github.com/example/project-one",
            description="Python API",
            language="Python",
            stars=5,
            has_license=True,
            topics=["python", "api"],
        ),

        RepositorySummary(
            name="project-two",
            url="https://github.com/example/project-two",
            language="TypeScript",
            stars=2,
        ),

        RepositorySummary(
            name="forked-project",
            url="https://github.com/example/forked-project",
            language="Python",
            is_fork=True,
            stars=20,
        ),
    ]


def test_invalid_username():

    with pytest.raises(ValidationError):

        PortfolioRequest(
            username="../invalid"
        )


def test_repository_limit():

    with pytest.raises(ValidationError):

        PortfolioRequest(
            username="example",
            max_repositories=101,
        )


def test_repository_counts(repositories):

    result = analyze_repositories(
        "example",
        repositories,
    )

    assert result.analyzed_repositories == 3
    assert result.original_repositories == 2
    assert result.forked_repositories == 1


def test_language_distribution(repositories):

    result = analyze_repositories(
        "example",
        repositories,
    )

    assert len(result.languages) == 2

    assert all(
        language.percentage == 50
        for language in result.languages
    )


def test_metadata_coverage(repositories):

    result = analyze_repositories(
        "example",
        repositories,
    )

    assert result.description_coverage_percent == 50
    assert result.license_coverage_percent == 50
    assert result.topic_coverage_percent == 50


def test_fork_stars_excluded(repositories):

    result = analyze_repositories(
        "example",
        repositories,
    )

    assert result.total_stars == 7


def test_recommendations(repositories):

    result = analyze_repositories(
        "example",
        repositories,
    )

    assert result.recommendations

    assert any(
        "descriptions" in recommendation
        for recommendation in result.recommendations
    )


def test_empty_portfolio():

    result = analyze_repositories(
        "example",
        [],
    )

    assert result.analyzed_repositories == 0
    assert result.languages == []
    assert result.description_coverage_percent == 0


def test_github_provider():

    def handler(request):

        assert request.url.host == "api.github.com"

        return httpx.Response(
            200,
            json=[
                {
                    "name": "test-project",
                    "html_url": (
                        "https://github.com/example/test-project"
                    ),
                    "language": "Python",
                    "description": "Demo API",
                    "stargazers_count": 3,
                    "fork": False,
                    "private": False,
                    "archived": False,
                    "license": {"key": "mit"},
                    "topics": ["python"],
                }
            ],
        )

    provider = GitHubProvider(
        transport=httpx.MockTransport(handler)
    )

    result = asyncio.run(
        analyze_portfolio(
            PortfolioRequest(username="example"),
            provider,
        )
    )

    assert result.analyzed_repositories == 1
    assert result.total_stars == 3


@pytest.mark.parametrize(
    "status,error",
    [
        (404, GitHubNotFoundError),
        (429, GitHubRateLimitError),
        (500, GitHubUnavailableError),
    ],
)
def test_github_errors(status, error):

    provider = GitHubProvider(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(status)
        )
    )

    with pytest.raises(error):

        asyncio.run(
            provider.repositories(
                PortfolioRequest(
                    username="example"
                )
            )
        )


def test_authentication_required():

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/portfolio/analyze",
            json={"username": "example"},
        )

        assert response.status_code == 401


def test_portfolio_api(repositories):

    app.dependency_overrides[get_current_user] = (
        lambda: SimpleNamespace(
            id=uuid4(),
            is_active=True,
        )
    )

    try:

        result = analyze_repositories(
            "example",
            repositories,
        )

        with patch(
            "app.api.portfolio.analyze_portfolio",
            return_value=result,
        ):

            with TestClient(app) as client:

                response = client.post(
                    "/api/v1/portfolio/analyze",
                    json={"username": "example"},
                )

                assert response.status_code == 200

                assert response.json()[
                    "analyzed_repositories"
                ] == 3

    finally:

        app.dependency_overrides.pop(
            get_current_user,
            None,
        )