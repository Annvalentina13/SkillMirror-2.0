from app.schemas.opportunity import (
    Opportunity,
    OpportunitySearch,
    OpportunitySearchResult,
)
from app.services.providers.base import OpportunityProvider


# Synthetic records for development and testing.
# These are not genuine employment opportunities.

MOCK_JOBS = [
    (
        "Python Backend Developer",
        "Demo Technology",
        "Chennai",
        "full_time",
        "Python, FastAPI, PostgreSQL, Git, Docker",
        400000, 800000
    ),
    (
        "Machine Learning Intern",
        "Demo AI Labs",
        "Bengaluru",
        "internship",
        "Python, PyTorch, Pandas, NumPy, Machine Learning",
        None, None
    ),
    (
        "Frontend Developer",
        "Demo Digital",
        "Hyderabad",
        "full_time",
        "React, TypeScript, JavaScript, HTML, CSS, Git",
        350000, 700000
    ),
    (
        "Data Analyst",
        "Demo Analytics",
        "Chennai",
        "full_time",
        "Python, SQL, Excel, Power BI, Pandas",
        300000, 600000
    ),
    (
        "Full Stack Developer",
        "Demo Software",
        "Pune",
        "full_time",
        "React, Python, FastAPI, PostgreSQL, Docker",
        500000, 1000000
    ),
    (
        "Data Science Intern",
        "Demo Research",
        "Mumbai",
        "internship",
        "Python, NumPy, Pandas, Scikit-learn, Statistics",
        None, None
    ),
    (
        "DevOps Engineer",
        "Demo Cloud",
        "Bengaluru",
        "full_time",
        "Linux, Docker, Kubernetes, Git, AWS, Python",
        600000, 1200000
    ),
    (
        "Software Engineering Intern",
        "Demo Engineering",
        "Chennai",
        "internship",
        "Python, Git, SQL, Data Structures",
        None, None
    ),
]


class MockProvider(OpportunityProvider):

    @property
    def name(self) -> str:
        return "mock"

    async def search(
        self,
        request: OpportunitySearch
    ) -> OpportunitySearchResult:

        opportunities = []

        query = request.query.casefold().strip()
        location = request.location.casefold().strip()

        for index, job in enumerate(MOCK_JOBS, start=1):

            (
                title, company, city,
                employment, skills,
                salary_min, salary_max
            ) = job

            # Current synthetic dataset covers India only.
            if request.country != "in":
                continue

            searchable = (
                f"{title} {company} {skills}"
            ).casefold()

            if not all(
                term in searchable
                for term in query.split()
            ):
                continue

            if location and location not in city.casefold():
                continue

            if (
                request.employment_type != "all"
                and employment != request.employment_type
            ):
                continue

            opportunities.append(
                Opportunity(
                    id=f"mock:in:{index}",
                    provider=self.name,
                    title=title,
                    company=company,
                    location=city,
                    country="in",
                    description=(
                        "Synthetic demonstration listing. "
                        f"Skills: {skills}."
                    ),
                    category="Technology",
                    employment_type=employment,
                    salary_min=salary_min,
                    salary_max=salary_max,
                    salary_currency="INR",
                    salary_is_predicted=None,
                    apply_url=(
                        f"https://example.invalid/demo/{index}"
                    ),
                )
            )

        total = len(opportunities)

        start = (request.page - 1) * request.page_size
        end = start + request.page_size

        return OpportunitySearchResult(
            provider=self.name,
            query=request.query,
            country=request.country,
            page=request.page,
            page_size=request.page_size,
            total_results=total,
            opportunities=opportunities[start:end],
            warnings=[
                "DEMO DATA: These are synthetic job listings.",
                "Salary values are illustrative annual INR amounts.",
                "Application links are non-functional placeholders.",
                "No real labour market conclusions should be drawn.",
            ],
        )