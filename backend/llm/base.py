from abc import ABC, abstractmethod
from backend.models.schemas import DocClassification, Tier1Card, ProgressClaimCard, GeotechnicalReportCard


class LLMProvider(ABC):
    @abstractmethod
    def classify(self, text: str) -> DocClassification: ...

    @abstractmethod
    def summarise_tier1(self, text: str) -> Tier1Card: ...

    @abstractmethod
    def summarise_progress_claim(self, text: str) -> ProgressClaimCard: ...

    @abstractmethod
    def summarise_geotechnical(self, text: str) -> GeotechnicalReportCard: ...

    @abstractmethod
    def summarise_structured(
        self,
        text: str,
        schema_class: type,
        instruction: str,
        max_chars: int = 10000,
    ) -> Tier1Card:
        """Generic structured extraction for all typed cards beyond the legacy methods."""
        ...
