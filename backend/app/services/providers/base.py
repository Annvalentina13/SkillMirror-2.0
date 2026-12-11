from abc import ABC, abstractmethod

from app.schemas.opportunity import (
    OpportunitySearch,
    OpportunitySearchResult,
)


class ProviderError(RuntimeError):
    """External opportunity provider failure."""


class ProviderConfigurationError(ProviderError):
    """Missing or invalid provider configuration."""


class ProviderUnavailableError(ProviderError):
    """Provider temporarily unavailable."""


class ProviderRateLimitError(ProviderError):
    """Provider request limit reached."""


class OpportunityProvider(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    async def search(
        self,
        request: OpportunitySearch
    ) -> OpportunitySearchResult:
        raise NotImplementedError