import logging
from html import unescape

import httpx
from pydantic import ValidationError

from app.core.config import Settings
from app.schemas.opportunity import (
    Opportunity,
    OpportunitySearch,
    OpportunitySearchResult,
)
from app.services.providers.base import (
    OpportunityProvider,
    ProviderConfigurationError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)

logger = logging.getLogger(__name__)

BASE_URL = "https://api.adzuna.com/v1/api/jobs"

CURRENCIES = {
    "in": "INR",
    "gb": "GBP",
    "us": "USD",
    "ca": "CAD",
    "au": "AUD",
    "de": "EUR",
    "fr": "EUR",
    "sg": "SGD",
    "nl": "EUR",
    "nz": "NZD",
}


class AdzunaProvider(OpportunityProvider):

    def __init__(
        self,
        settings: Settings,
        transport: httpx.AsyncBaseTransport | None = None
    ):
        self.settings = settings
        self.transport = transport

    @property
    def name(self) -> str:
        return "adzuna"

    def _credentials(self) -> tuple[str, str]:

        app_id = self.settings.adzuna_app_id
        secret = self.settings.adzuna_app_key

        if not app_id or secret is None:
            raise ProviderConfigurationError(
                "Adzuna credentials are not configured."
            )

        app_key = secret.get_secret_value()

        if not app_key:
            raise ProviderConfigurationError(
                "Adzuna application key is empty."
            )

        return app_id, app_key

    def _normalize(
        self,
        raw: dict,
        country: str
    ) -> Opportunity:

        salary_predicted = raw.get(
            "salary_is_predicted"
        )

        return Opportunity(
            id=f"adzuna:{country}:{raw['id']}",
            provider=self.name,
            title=unescape(
                raw.get("title") or "Untitled opportunity"
            ),
            company=(
                (raw.get("company") or {})
                .get("display_name") or "Unknown"
            ),
            location=(
                (raw.get("location") or {})
                .get("display_name") or "Unspecified"
            ),
            country=country,
            description=unescape(
                raw.get("description") or ""
            ),
            category=(
                (raw.get("category") or {}).get("label")
            ),
            employment_type=raw.get("contract_time"),
            contract_type=raw.get("contract_type"),
            salary_min=raw.get("salary_min"),
            salary_max=raw.get("salary_max"),
            salary_currency=CURRENCIES.get(country),
            salary_is_predicted=(
                str(salary_predicted).lower() in ("1", "true")
                if salary_predicted is not None
                else None
            ),
            posted_at=raw.get("created"),
            apply_url=raw["redirect_url"],
        )

    async def search(
        self,
        request: OpportunitySearch
    ) -> OpportunitySearchResult:

        app_id, app_key = self._credentials()

        url = (
            f"{BASE_URL}/"
            f"{request.country}/search/{request.page}"
        )

        params = {
            "app_id": app_id,
            "app_key": app_key,
            "what": request.query,
            "results_per_page": request.page_size,
            "content-type": "application/json",
        }

        if request.location:
            params["where"] = request.location

        if request.employment_type == "full_time":
            params["full_time"] = 1

        elif request.employment_type == "part_time":
            params["part_time"] = 1

        elif request.employment_type == "contract":
            params["contract"] = 1

        elif request.employment_type == "internship":
            params["what"] = (
                f"{request.query} internship"
            )

        try:
            async with httpx.AsyncClient(
                timeout=self.settings.job_api_timeout,
                transport=self.transport,
                follow_redirects=False,
            ) as client:

                response = await client.get(
                    url,
                    params=params,
                    headers={"Accept": "application/json"},
                )

        except httpx.RequestError:
            raise ProviderUnavailableError(
                "Unable to connect to the job provider."
            ) from None

        if response.status_code in (401, 403):
            raise ProviderConfigurationError(
                "The job provider rejected its credentials."
            )

        if response.status_code == 429:
            raise ProviderRateLimitError(
                "Job provider request limit reached."
            )

        if not response.is_success:
            raise ProviderUnavailableError(
                "Job provider returned an unsuccessful response."
            )

        try:
            data = response.json()

            if not isinstance(data, dict):
                raise ValueError("Expected JSON object.")

            results = data.get("results", [])

            if not isinstance(results, list):
                raise ValueError("Expected results list.")

        except (ValueError, TypeError):
            raise ProviderUnavailableError(
                "Invalid response from job provider."
            ) from None

        opportunities = []
        skipped = 0

        for raw in results:

            try:
                if not isinstance(raw, dict):
                    raise TypeError("Invalid job record.")

                opportunities.append(
                    self._normalize(raw, request.country)
                )

            except (
                KeyError,
                TypeError,
                ValueError,
                AttributeError,
                ValidationError
            ):
                skipped += 1

        warnings = []

        if skipped:
            warnings.append(
                f"{skipped} invalid records were excluded."
            )

        if request.employment_type == "internship":
            warnings.append(
                "Internships are identified using keyword search."
            )

        try:
            total = max(
                0,
                int(data.get("count", len(opportunities)))
            )
        except (ValueError, TypeError):
            total = len(opportunities)
            warnings.append("Provider total was unavailable.")

        return OpportunitySearchResult(
            provider=self.name,
            query=request.query,
            country=request.country,
            page=request.page,
            page_size=request.page_size,
            total_results=total,
            opportunities=opportunities,
            warnings=warnings,
        )