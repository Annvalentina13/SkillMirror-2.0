from collections import Counter

from app.schemas.portfolio import (
    PortfolioRequest,
    PortfolioResponse,
    RepositorySummary,
    LanguageDistribution,
)

from app.services.providers.github import GitHubProvider


def percentage(count: int, total: int) -> float:

    if total == 0:
        return 0.0

    return round(
        100 * count / total,
        2,
    )


def analyze_repositories(
    username: str,
    repositories: list[RepositorySummary],
) -> PortfolioResponse:

    total = len(repositories)

    original = [
        repo for repo in repositories
        if not repo.is_fork
    ]

    original_count = len(original)

    language_counts = Counter(
        repo.language
        for repo in original
        if repo.language
    )

    languages = [
        LanguageDistribution(
            language=language,
            repositories=count,
            percentage=percentage(
                count,
                original_count,
            ),
        )
        for language, count in
        language_counts.most_common()
    ]

    described = sum(
        bool(repo.description and repo.description.strip())
        for repo in original
    )

    licensed = sum(
        repo.has_license
        for repo in original
    )

    tagged = sum(
        bool(repo.topics)
        for repo in original
    )

    description_coverage = percentage(
        described,
        original_count,
    )

    license_coverage = percentage(
        licensed,
        original_count,
    )

    topic_coverage = percentage(
        tagged,
        original_count,
    )

    recommendations = []

    if original_count == 0:

        recommendations.append(
            "Create and document an original project."
        )

    else:

        if description_coverage < 80:

            recommendations.append(
                "Add clear descriptions to your repositories."
            )

        if license_coverage < 80:

            recommendations.append(
                "Review whether an appropriate license "
                "is needed for projects you own."
            )

        if topic_coverage < 80:

            recommendations.append(
                "Add relevant technology and project topics."
            )

        if original_count < 3:

            recommendations.append(
                "Develop additional focused projects "
                "demonstrating complementary skills."
            )

        recommendations.append(
            "Document architecture, installation, usage "
            "and project limitations in your README files."
        )

        recommendations.append(
            "Include automated tests and reproducible "
            "development instructions."
        )

    return PortfolioResponse(
        username=username,
        analyzed_repositories=total,
        original_repositories=original_count,
        forked_repositories=sum(
            repo.is_fork for repo in repositories
        ),
        archived_repositories=sum(
            repo.archived for repo in repositories
        ),
        total_stars=sum(
            repo.stars for repo in original
        ),
        description_coverage_percent=description_coverage,
        license_coverage_percent=license_coverage,
        topic_coverage_percent=topic_coverage,
        languages=languages,
        repositories=repositories,
        recommendations=recommendations,
        warnings=[
            "Analysis covers retrieved public repositories only.",
            "Programming languages represent primary repository "
            "languages, not verified user proficiency.",
            "Repository metadata does not establish code quality.",
            "Stars and repository counts do not establish employability.",
            "README contents and test coverage were not inspected.",
        ],
    )


async def analyze_portfolio(
    request: PortfolioRequest,
    provider: GitHubProvider | None = None,
) -> PortfolioResponse:

    provider = provider or GitHubProvider()

    repositories = await provider.repositories(
        request
    )

    return analyze_repositories(
        request.username,
        repositories,
    )