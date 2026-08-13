from backend.llm.base import LLMProvider
from backend.models.schemas import DocClassification, DocType


def classify_document(text: str, provider: LLMProvider) -> DocClassification:
    try:
        return provider.classify(text)
    except Exception as exc:
        return DocClassification(
            doc_type=DocType.UNKNOWN,
            confidence=0.0,
            reasoning=f"Classification failed: {exc}",
        )
