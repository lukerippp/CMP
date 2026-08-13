from abc import ABC, abstractmethod
from backend.models.schemas import DocClassification, Tier1Card, ProgressClaimCard


class LLMProvider(ABC):
    @abstractmethod
    def classify(self, text: str) -> DocClassification: ...

    @abstractmethod
    def summarise_tier1(self, text: str) -> Tier1Card: ...

    @abstractmethod
    def summarise_progress_claim(self, text: str) -> ProgressClaimCard: ...
