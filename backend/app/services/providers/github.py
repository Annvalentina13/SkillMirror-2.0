import httpx

from app.schemas.portfolio import (
    PortfolioRequest,
    RepositorySummary,
)


class GitHubError(RuntimeError):
    pass


class GitHubNotFoundError(GitHubError):
    pass


class GitHubRateLimitError(GitHubError):
    pass


class GitHubUnavailableError(GitHubError):
    pass


class GitHubProvider:

    def __init__(
        self,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.transport = transport

    async def repositories(
        self,
        request: PortfolioRequest,
    ) -> list[RepositorySummary]:

        url = (
            "https://api.github.com/users/"
            f"{request.username}/repos"
        )

        try:

            async with httpx.AsyncClient(
                timeout=15,
                transport=self.transport,
                follow_redirects=False,
            ) as client:

                response = await client.get(
                    url,
                    params={
                        "type": "owner",
                        "sort": "updated",
                        "direction": "desc",
                        "per_page": request.max_repositories,
                    },
                    headers={
                        "Accept": "application/vnd.github+json",
                        "User-Agent": "SkillMirror-Portfolio",
                    },
                )

        except httpx.RequestError:

            raise GitHubUnavailableError(
                "Unable to connect to GitHub."
            ) from None

        if response.status_code == 404:

            raise GitHubNotFoundError(
                "GitHub account not found."
            )

        if response.status_code == 429 or (
            response.status_code == 403
            and (
                response.headers.get(
                    "x-ratelimit-remaining"
                ) == "0"
                or "retry-after" in response.headers
            )
        ):

            raise GitHubRateLimitError(
                "GitHub request limit reached."
            )

        if not response.is_success:

            raise GitHubUnavailableError(
                "GitHub returned an unsuccessful response."
            )

        try:

            data = response.json()

            if not isinstance(data, list):
                raise ValueError("Invalid repository data.")

            repositories = []

            for item in data:

                if item.get("private", False):
                    continue

                repositories.append(
                    RepositorySummary(
                        name=item["name"],
                        url=item["html_url"],
                        description=item.get("description"),
                        language=item.get("language"),
                        stars=item.get("stargazers_count", 0),
                        forks=item.get("forks_count", 0),
                        is_fork=item.get("fork", False),
                        archived=item.get("archived", False),
                        has_license=bool(item.get("license")),
                        topics=item.get("topics") or [],
                        updated_at=item.get("updated_at"),
                    )
                )

        except (
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
        ):

            raise GitHubUnavailableError(
                "Invalid repository response."
            ) from None

        return repositories[:request.max_repositories]